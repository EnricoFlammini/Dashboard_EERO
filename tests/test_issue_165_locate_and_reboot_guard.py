"""Issue #165: a node's light blinks and goes back to how it was; reboots wait while eeroOS is being updated."""
import asyncio
import unittest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

from fastapi import HTTPException

from app.routers import network
from app.services import scheduler
from app.services.eero_client import eero_client


class BlinkTests(unittest.IsolatedAsyncioTestCase):
    async def blink(self, node, fail_at=None):
        states = []

        async def set_led(_id, on, node=None):
            states.append(on)
            if len(states) == fail_at:
                raise RuntimeError("cloud")

        level = AsyncMock()
        with patch.object(eero_client, "set_eero_led", set_led), patch.object(eero_client, "set_eero_led_brightness", level):
            try:
                await eero_client.blink_eero_led("1", node=node, blinks=2, interval=0)
            except RuntimeError:
                pass
        return states, level

    async def test_goes_back_to_the_starting_state(self):
        states, level = await self.blink({"led_on": True, "led_brightness": 40})
        self.assertEqual(states, [False, True, False, True])
        level.assert_awaited_once()
        self.assertEqual(level.await_args.args, ("1", 40))

        states, level = await self.blink({"led_on": False, "led_brightness": 0})
        self.assertEqual(states, [True, False, True, False])
        level.assert_not_awaited()

    async def test_failure_halfway_restores_the_light(self):
        states, _ = await self.blink({"led_on": True}, fail_at=3)
        self.assertEqual(states, [False, True, False, True])


class LocateRouteTests(unittest.IsolatedAsyncioTestCase):
    async def test_unknown_and_echo_nodes_are_refused(self):
        for node, status in ((None, 404), ({"id": "9", "is_echo_node": True}, 400)):
            with patch.object(network, "_find_cached_eero", return_value=node), self.assertRaises(HTTPException) as err:
                await network.locate_eero("9")
            self.assertEqual(err.exception.status_code, status)

    async def test_second_click_does_not_blink_twice(self):
        blink = AsyncMock(return_value={"led_on": True, "led_brightness": 100})
        with patch.object(network, "_find_cached_eero", return_value={"id": "9"}), patch.object(
            network.eero_client, "blink_eero_led", blink
        ), patch.object(network.background_poller, "patch_cached_eero_led", MagicMock()):
            await network.locate_eero("9")
            await network.locate_eero("9")
            await asyncio.gather(*network._locating_leds.values())
        blink.assert_awaited_once()
        self.assertEqual(network._locating_leds, {})


class RebootGuardTests(unittest.IsolatedAsyncioTestCase):
    async def run_schedule(self, updating):
        rule = {"id": 1, "name": "Night", "target_type": "all_nodes_reboot", "action": "reboot", "start_time": "03:00"}
        alert = AsyncMock()
        with patch.object(scheduler, "eero_update_in_progress", AsyncMock(return_value=updating)), patch.object(
            scheduler.db_service, "get_device_schedules", AsyncMock(return_value=[rule])
        ), patch.object(scheduler.db_service, "save_alert", alert), patch.object(
            eero_client, "reboot_network", AsyncMock()
        ) as reboot:
            engine = scheduler.ScheduleEngine()
            await engine.evaluate_schedules(datetime(2027, 1, 2, 3, 0))
        return reboot, alert

    async def test_reboot_waits_for_the_update(self):
        reboot, alert = await self.run_schedule(True)
        reboot.assert_not_awaited()
        self.assertIn("Night", str(alert.await_args))
        reboot, _ = await self.run_schedule(False)
        reboot.assert_awaited_once()

    async def test_fresh_cloud_state_is_checked(self):
        with patch.object(scheduler.notification_service, "is_eero_update_in_progress", side_effect=[False, True]), patch.object(
            eero_client, "get_network_updates", AsyncMock(return_value={"status": "updating"})
        ):
            self.assertTrue(await scheduler.eero_update_in_progress())
        with patch.object(scheduler.notification_service, "is_eero_update_in_progress", return_value=False), patch.object(
            eero_client, "get_network_updates", AsyncMock(side_effect=RuntimeError("offline"))
        ):
            self.assertFalse(await scheduler.eero_update_in_progress())


if __name__ == "__main__":
    unittest.main()
