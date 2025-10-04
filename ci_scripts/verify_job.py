#!/usr/bin/env python3
import logging
import subprocess
import sys
import pathlib

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
OUTPUT_DIR = PROJECT_DIR / pathlib.Path("output")

IMU_OUT_DIR = OUTPUT_DIR / pathlib.Path("imu") / pathlib.Path("static_analysis")
DEVFIXTURE_OUT_DIR = (
    OUTPUT_DIR / pathlib.Path("devfixture") / pathlib.Path("static_analysis")
)

logging.basicConfig(level=logging.DEBUG)

logging.info("Running verification job...")
try:
    IMU_OUT_DIR.mkdir(parents=True, exist_ok=True)
    DEVFIXTURE_OUT_DIR.mkdir(parents=True, exist_ok=True)

    # IMU checks
    logging.info(f"Verifying IMU schematic ERC")
    IMU_ERC_REPORT_PATH = IMU_OUT_DIR / pathlib.Path("erc_report.rpt")
    cmd = [
        "kicad-cli",
        "sch",
        "erc",
        "--severity-error",
        "--exit-code-violations",
        "-o",
        str(IMU_ERC_REPORT_PATH),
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

    logging.info(f"Verifying imu pcb DRC")
    IMU_DRC_REPORT_PATH = IMU_OUT_DIR / pathlib.Path("drc_report.rpt")
    cmd = [
        "kicad-cli",
        "pcb",
        "drc",
        "--severity-error",
        "--schematic-parity",
        "--exit-code-violations",
        "-o",
        str(IMU_DRC_REPORT_PATH),
        str(
            PROJECT_DIR
            / pathlib.Path("hardware/wibblywobblyimu/wibblywobblyimu.kicad_pcb")
        ),
    ]
    logging.info(f"Running command: {' '.join(cmd)}")
    subprocess.run(
        cmd,
        check=True,
    )

    # Devfixture checks
    logging.info(f"Verifying devfixture schematic ERC")
    DEVFIXTURE_ERC_REPORT_PATH = DEVFIXTURE_OUT_DIR / pathlib.Path("erc_report.rpt")
    cmd = [
        "kicad-cli",
        "sch",
        "erc",
        "--severity-error",
        "--exit-code-violations",
        "-o",
        str(DEVFIXTURE_ERC_REPORT_PATH),
        str(PROJECT_DIR / pathlib.Path("hardware/devfixture/devfixture.kicad_sch")),
    ]
    logging.info(f"Running command: {' '.join(cmd)}")
    subprocess.run(
        cmd,
        check=True,
    )

    logging.info(f"Verifying devfixture pcb DRC")
    DEVFIXTURE_DRC_REPORT_PATH = DEVFIXTURE_OUT_DIR / pathlib.Path("drc_report.rpt")
    cmd = [
        "kicad-cli",
        "pcb",
        "drc",
        "--severity-error",
        "--schematic-parity",
        "--exit-code-violations",
        "-o",
        str(DEVFIXTURE_DRC_REPORT_PATH),
        str(PROJECT_DIR / pathlib.Path("hardware/devfixture/devfixture.kicad_pcb")),
    ]
    logging.info(f"Running command: {' '.join(cmd)}")
    subprocess.run(
        cmd,
        check=True,
    )

    logging.info("All checks passed successfully.")
except subprocess.CalledProcessError as e:
    logging.error(f"Command failed with exit code {e.returncode}")
    sys.exit(e.returncode)
except Exception as e:
    logging.error(f"Unexpected error: {e}")
    sys.exit(1)
