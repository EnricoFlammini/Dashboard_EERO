"""When a status change deserves a notification. Same rules as ``StatusNotifier`` in the macOS app (DesktopCore)."""

from dataclasses import dataclass

from . import status as st

# How many readings in a row make a level count
CONFIRMATIONS = 2

PROBLEM = "problem"
RECOVERED = "recovered"


@dataclass
class Notice:
    kind: str  # PROBLEM or RECOVERED
    status: st.Status


class StatusNotifier:
    """
    Feed it every status reading; it answers with a Notice when one is due.

    - A level must be seen in two readings in a row before it counts, so a one-off hiccup is not announced.
    - The first settled level after launch is the baseline: starting the app never notifies.
    - A notice is sent when the level gets worse (connected -> issues or disconnected, issues -> disconnected).
      Going from disconnected to issues (better, but not fixed) is quiet.
    - "Back to normal" is sent only after a problem notice that was really delivered, so a blip nobody was told about,
      or a problem that happened while notifications were off, is not announced either.
    - Right after the PC wakes (``hold_back``), a problem is held back, because the network often needs a few
      seconds; if it is still there on the first reading after the hold ends, it is announced then.
    - The unknown level (starting, or waiting for a login) is ignored and changes nothing.
    """

    def __init__(self) -> None:
        self._settled: str | None = None
        self._candidate: str | None = None
        self._readings = 0
        self._announced_problem = False
        self._owes_problem_notice = False

    def observe(self, status: st.Status, notify: bool = True, hold_back: bool = False) -> Notice | None:
        if status.level == st.UNKNOWN:
            self._candidate, self._readings = None, 0
            return None
        if status.level == self._candidate:
            self._readings += 1
        else:
            self._candidate, self._readings = status.level, 1
        if self._readings < CONFIRMATIONS:
            return None

        previous = self._settled
        if previous is None:
            self._settled = status.level  # the baseline
            return None
        if previous == status.level:
            # Nothing changed, but a problem that was held back may be due now.
            if not (self._owes_problem_notice and notify and not hold_back and status.level != st.CONNECTED):
                return None
            self._owes_problem_notice = False
            self._announced_problem = True
            return Notice(PROBLEM, status)
        self._settled = status.level

        if status.level == st.CONNECTED:
            self._owes_problem_notice = False
            if not self._announced_problem:
                return None
            self._announced_problem = False
            return Notice(RECOVERED, status) if notify else None
        if status.level == st.ISSUES and previous != st.CONNECTED:
            return None  # from disconnected: better, not fixed
        return self._problem(status, notify, hold_back)

    def announce_problem(self, status: st.Status, notify: bool = True) -> Notice | None:
        """For a problem the app knows about without a reading, such as a backend that keeps stopping."""
        self._settled = self._candidate = status.level
        self._readings = CONFIRMATIONS
        self._owes_problem_notice = False
        if not notify:
            return None
        self._announced_problem = True
        return Notice(PROBLEM, status)

    def _problem(self, status: st.Status, notify: bool, hold_back: bool) -> Notice | None:
        if not notify:
            return None
        if hold_back:
            self._owes_problem_notice = True
            return None
        self._owes_problem_notice = False  # announced now: nothing is owed any more
        self._announced_problem = True
        return Notice(PROBLEM, status)
