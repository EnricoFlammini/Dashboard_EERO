"""Issue #203: the port forward and DHCP reservation lists can be collapsed, and a search opens them."""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JS = (ROOT / "app/static/js/modules/automations.js").read_text(encoding="utf-8")
HTML = (ROOT / "app/templates/components/automations_section.html").read_text(encoding="utf-8")


class RulesHubTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_lists_start_closed_remember_the_choice_and_open_on_search(self):
        state = re.search(r"    rulesHubOpen: .*?\}\)\(\),\n", JS, re.S).group(0)
        methods = "".join(
            re.search(rf"    {name}\(list\) \{{.*?\n    \}},\n", JS, re.S).group(0)
            for name in ("isRulesHubListOpen", "toggleRulesHubList")
        )
        script = """
          const store = {}; let broken = false;
          Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: {
            getItem: k => { if (broken) throw new Error('blocked'); return store[k] ?? null; },
            setItem: (k, v) => { if (broken) throw new Error('blocked'); store[k] = v; } } });
          const make = () => ({ rulesHubFilter: '', %s %s });
          const see = o => ['forwards', 'reservations'].map(l => o.isRulesHubListOpen(l));
          const out = []; let o = make(); out.push(see(o));
          o.toggleRulesHubList('reservations'); out.push(see(o)); out.push(see(make()));
          o = make(); o.rulesHubFilter = 'nas'; out.push(see(o)); o.rulesHubFilter = ' '; out.push(see(o));
          store.eero_rules_hub_open = 'not json'; out.push(see(make()));
          broken = true; o = make(); o.toggleRulesHubList('forwards'); out.push(see(o));
          console.log(JSON.stringify(out));""" % (state, methods)
        out = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), [
            [False, False], [False, True], [False, True], [True, True], [False, True], [False, False], [True, False],
        ])

    def test_both_lists_are_collapsible_and_scroll_inside(self):
        for kind in ("forwards", "reservations"):
            self.assertIn(f"toggleRulesHubList('{kind}')", HTML)
            self.assertRegex(HTML, rf'id="rules-hub-{kind}" x-show="isRulesHubListOpen\(\'{kind}\'\)"[^>]*overflow-y-auto')


if __name__ == "__main__":
    unittest.main()
