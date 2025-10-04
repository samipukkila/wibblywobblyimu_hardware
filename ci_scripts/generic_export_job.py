#!/usr/bin/env python3
import logging
import subprocess
import sys
import pathlib

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
OUTPUT_DIR = PROJECT_DIR / pathlib.Path("output")

IMU_OUT_DIR = OUTPUT_DIR / pathlib.Path("imu") / pathlib.Path("generic")
DEVFIXTURE_OUT_DIR = OUTPUT_DIR / pathlib.Path("devfixture") / pathlib.Path("generic")

logging.basicConfig(level=logging.DEBUG)

logging.info("Running generic export...")
try:
    IMU_OUT_DIR.mkdir(parents=True, exist_ok=True)
    DEVFIXTURE_OUT_DIR.mkdir(parents=True, exist_ok=True)

    logging.info(f"Exporting IMU schematics as PDF")
    IMU_SCH_PDF_PATH = IMU_OUT_DIR / pathlib.Path("wibblywobblyimu_schematic.pdf")
    cmd = [
        "kicad-cli",
        "sch",
        "export",
        "pdf",
        "-o",
        str(IMU_SCH_PDF_PATH),
        str(
            PROJECT_DIR
            / pathlib.Path("hardware/wibblywobblyimu/wibblywobblyimu.kicad_sch")
        ),
    ]
    logging.info(f"Running command: {' '.join(cmd)}")
    subprocess.run(
        cmd,
        check=True,
    )

    logging.info(f"Exporting devfixture schematics as PDF")
    DEVFIXTURE_SCH_PDF_PATH = DEVFIXTURE_OUT_DIR / pathlib.Path(
        "devfixture_schematic.pdf"
    )
    cmd = [
        "kicad-cli",
        "sch",
        "export",
        "pdf",
        "-o",
        str(DEVFIXTURE_SCH_PDF_PATH),
        str(PROJECT_DIR / pathlib.Path("hardware/devfixture/devfixture.kicad_sch")),
    ]
    logging.info(f"Running command: {' '.join(cmd)}")
    subprocess.run(
        cmd,
        check=True,
    )

    logging.info("All generic files exported successfully.")
except subprocess.CalledProcessError as e:
    logging.error(f"Command failed with exit code {e.returncode}")
    sys.exit(e.returncode)
except Exception as e:
    logging.error(f"Unexpected error: {e}")
    sys.exit(1)
