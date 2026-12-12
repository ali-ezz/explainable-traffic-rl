"""Make sure SUMO_HOME is set before `sumo_rl` / `traci` are imported.

If the variable is missing it is derived from the `sumo` package installed by `pip install eclipse-sumo`.
"""
import os
import sys


def ensure_sumo_home():
    if os.environ.get("SUMO_HOME"):
        return os.environ["SUMO_HOME"]
    try:
        import sumo                                  # provided by the eclipse-sumo wheel
        home = sumo.SUMO_HOME
    except (ImportError, AttributeError):
        raise RuntimeError("SUMO was not found. Run `pip install -r requirements.txt` (installs eclipse-sumo), "
                           "or set the SUMO_HOME environment variable to your SUMO installation folder.") from None
    os.environ["SUMO_HOME"] = home
    return home


ensure_sumo_home()
if "--gui" not in sys.argv:                          # sumo-gui cannot run through libsumo
    os.environ.setdefault("LIBSUMO_AS_TRACI", "1")    # fast in-process SUMO
