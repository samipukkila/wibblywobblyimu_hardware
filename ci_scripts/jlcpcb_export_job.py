#!/usr/bin/env python3
import logging
import subprocess
import sys
import pathlib

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
OUTPUT_DIR = PROJECT_DIR / pathlib.Path("output")

IMU_OUT_DIR = OUTPUT_DIR / pathlib.Path("imu") / pathlib.Path("jlcpcb")
DEVFIXTURE_OUT_DIR = OUTPUT_DIR / pathlib.Path("devfixture") / pathlib.Path("jlcpcb")

logging.basicConfig(level=logging.DEBUG)

logging.info("Running JLCPCB export...")
try:
    IMU_OUT_DIR.mkdir(parents=True, exist_ok=True)
    DEVFIXTURE_OUT_DIR.mkdir(parents=True, exist_ok=True)

    logging.info(f"Exporting IMU JLCPCB files")
    cmd = [
        "python3",
        str(
            PROJECT_DIR
            / pathlib.Path("scripts")
            / pathlib.Path("generate_jlcpcb_files.py")
        ),
        str(pathlib.Path("hardware/wibblywobblyimu/wibblywobblyimu.kicad_sch")),
        str(pathlib.Path("hardware/wibblywobblyimu/wibblywobblyimu.kicad_pcb")),
        str(pathlib.Path("hardware/wibblywobblyimu/jlcpcb_rot.csv")),
        str(IMU_OUT_DIR),
    ]
    logging.info(f"Running command: {' '.join(cmd)}")
    subprocess.run(
        cmd,
        check=True,
    )

    logging.info(f"Exporting devfixture JLCPCB files")
    cmd = [
        "python3",
        str(
            PROJECT_DIR
            / pathlib.Path("scripts")
            / pathlib.Path("generate_jlcpcb_files.py")
        ),
        str(pathlib.Path("hardware/devfixture/devfixture.kicad_sch")),
        str(pathlib.Path("hardware/devfixture/devfixture.kicad_pcb")),
        str(pathlib.Path("hardware/devfixture/jlcpcb_rot.csv")),
        str(DEVFIXTURE_OUT_DIR),
    ]
    logging.info(f"Running command: {' '.join(cmd)}")
    subprocess.run(
        cmd,
        check=True,
    )

    logging.info("All JLCPCB files exported successfully.")
except subprocess.CalledProcessError as e:
    logging.error(f"Command failed with exit code {e.returncode}")
    sys.exit(e.returncode)
except Exception as e:
    logging.error(f"Unexpected error: {e}")
    sys.exit(1)
