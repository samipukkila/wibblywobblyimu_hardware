import argparse
import logging
import pathlib
import tempfile
import subprocess
import zipfile
from typing import List, Dict
import csv
from dataclasses import dataclass
import re

logging.basicConfig(level=logging.INFO)


@dataclass
class PosRow:
    Ref: str
    PosX: float
    PosY: float
    Side: str
    Rot: float
    Package: str


def produce_gerbers(pcb_file: pathlib.Path, output_file: pathlib.Path):
    with tempfile.TemporaryDirectory() as tempdir:
        tempdir = pathlib.Path(tempdir)
        logging.info(f"Producing Gerbers for {pcb_file} in {tempdir}")
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "export",
                "gerbers",
                "--layers",
                "F.Cu,F.Paste,F.Silkscreen,F.Mask,B.Cu,B.Paste,B.Silkscreen,B.Mask,Edge.Cuts,In1.Cu,In2.Cu",
                "--subtract-soldermask",
                "-o",
                str(tempdir),
                str(pcb_file.resolve()),
            ],
            check=True,
        )

        logging.info(f"Producing Drill files for {pcb_file} in {tempdir}")
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "export",
                "drill",
                "--format",
                "gerber",
                "--drill-origin",
                "absolute",
                "--excellon-zeros-format",
                "decimal",
                "--excellon-oval-format",
                "alternate",
                "--excellon-units",
                "mm",
                "--excellon-separate-th",
                "-o",
                str(tempdir),
                str(pcb_file.resolve()),
            ],
            check=True,
        )

        print(list(tempdir.iterdir()))

        logging.info(f"Producing Zip file {output_file}")
        with zipfile.ZipFile(str(output_file), "w", zipfile.ZIP_DEFLATED) as zip_ref:
            for name in tempdir.iterdir():
                if name.is_file():
                    logging.debug(f"Adding {name} to zip")
                    zip_ref.write(name, arcname=name.name)


def generate_jlcpcb_bom_file(
    input_data: List[Dict[str, str]], output_path: pathlib.Path
) -> None:
    """
    Generate a JLCPCB-compatible BOM CSV file from input data.

    Args:
        input_data (List[Dict[str, str]]): List of dictionaries containing BOM data.
        output_path (Path): Path to write the output CSV file.
    """
    with output_path.open("w") as output_file:
        target_headers = ["Designator", "Comment", "Footprint", "JLCPCB Part"]
        writer = csv.DictWriter(output_file, fieldnames=target_headers)
        writer.writeheader()
        for row in input_data:
            translated_row = {
                "Designator": row["Designator"],
                "Comment": row["Comment"],
                "Footprint": row["Footprint"].split(":")[1],
                "JLCPCB Part": row["JLCPCB Part"],
            }
            writer.writerow(translated_row)


def export_bom(input_path: pathlib.Path) -> List[Dict[str, str]]:
    """
    Export the BOM from a KiCad schematic using kicad-cli and return it as a list of dictionaries.

    Args:
        input_path (Path): Path to the KiCad schematic file.

    Returns:
        List[Dict[str, str]]: List of BOM entries as dictionaries.
    """
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=True) as temp_file:
        output_path = pathlib.Path(temp_file.name)
        cmd = [
            "kicad-cli",
            "sch",
            "export",
            "bom",
            "--fields",
            "Reference,Value,Footprint,MPN,Datasheet",
            "--labels",
            "Designator,Comment,Footprint,JLCPCB Part,Datasheet",
            "--exclude-dnp",
            "-o",
            str(output_path.resolve()),
            str(input_path.resolve()),
        ]
        logging.debug(f"Running command: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)

        reader = csv.DictReader(output_path.open())
        return list(reader)


def produce_bom(sch_file: pathlib.Path, output_file: pathlib.Path):
    exported_bom = export_bom(sch_file)
    generate_jlcpcb_bom_file(exported_bom, output_file)


class JlcPcbRotationFixer:
    def __init__(self, rot_db_path: pathlib.Path):
        """
        Initialize the JlcPcbRotationFixer with a rotation database.

        Args:
            rot_db_path (Path): Path to the CSV file containing rotation corrections.
        """
        self.rot_db = []
        with rot_db_path.open() as rot_db_file:
            reader = csv.DictReader(rot_db_file)
            for row in reader:
                self.rot_db.append(
                    {
                        "Footprint pattern": row["Footprint pattern"],
                        "Rotation": float(row["Rotation"]),
                    }
                )

    def fix_rotation(self, original_rotation: float, package: str) -> float:
        """
        Fix the rotation for a given package using the rotation database.

        Args:
            original_rotation (float): The original rotation value.
            package (str): The package name to match against the rotation database.

        Returns:
            float: The corrected rotation value.
        """
        for row in self.rot_db:
            if re.match(row["Footprint pattern"], package):
                new_rotation = (original_rotation + row["Rotation"]) % 360
                logging.debug(
                    f"Rotation fixed for {package}: {original_rotation} + {row['Rotation']} = {new_rotation}"
                )
                return new_rotation
        return float(original_rotation)


def fix_jlcpcb_pos_file_rotations(
    rows: List[PosRow], rot_db: JlcPcbRotationFixer
) -> List[PosRow]:
    """
    Apply rotation corrections to a list of POS rows using the provided JlcPcbRotationFixer.

    Args:
        rows (List[PosRow]): List of POS rows to process.
        rot_db (JlcPcbRotationFixer): The JlcPcbRotationFixer instance with rotation corrections.

    Returns:
        List[PosRow]: List of POS rows with corrected rotations.
    """
    fixed_rows = []
    for row in rows:
        fixed_row = row
        fixed_row.Rot = rot_db.fix_rotation(row.Rot, row.Package)
        fixed_rows.append(fixed_row)
    return fixed_rows


def export_pos(input_path: pathlib.Path) -> List[PosRow]:
    """
    Export the POS file from a KiCad PCB file and parse it into a list of PosRow objects.

    Args:
        input_path (Path): Path to the input KiCad PCB file.

    Returns:
        List[PosRow]: List of parsed POS rows.
    """
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=True) as pos_temp:
        pos_temp_path = pathlib.Path(pos_temp.name)
        cmd = [
            "kicad-cli",
            "pcb",
            "export",
            "pos",
            "-o",
            str(pos_temp_path.resolve()),
            "--side",
            "both",
            "--format",
            "csv",
            "--units",
            "mm",
            "--exclude-dnp",
            str(input_path.resolve()),
        ]
        logging.debug(f"Running command: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)

        reader = csv.DictReader(pos_temp_path.open())
        pos_data = [
            PosRow(
                Ref=row["Ref"],
                PosX=float(row["PosX"]),
                PosY=float(row["PosY"]),
                Side=row["Side"],
                Rot=float(row["Rot"]),
                Package=row["Package"],
            )
            for row in reader
        ]
        return pos_data


def produce_pos(
    rot_db_path: pathlib.Path, pcb_file: pathlib.Path, output_path: pathlib.Path
) -> None:
    rot_db = JlcPcbRotationFixer(rot_db_path)

    pos_data = export_pos(pcb_file)
    fixed_pos_data = fix_jlcpcb_pos_file_rotations(pos_data, rot_db)

    with output_path.open("w") as output_file:
        writer = csv.DictWriter(
            output_file,
            fieldnames=["Designator", "Mid X", "Mid Y", "Layer", "Rotation"],
        )
        writer.writeheader()
        for row in fixed_pos_data:
            writer.writerow(
                {
                    "Designator": row.Ref,
                    "Mid X": row.PosX,
                    "Mid Y": row.PosY,
                    "Layer": row.Side.replace("top", "Top").replace("bottom", "Bottom"),
                    "Rotation": row.Rot,
                }
            )
    logging.info(f"POS file exported and saved to {output_path.resolve()}")


def main(params):
    params.output_directory.mkdir(parents=True, exist_ok=True)

    gerber_output = params.output_directory / pathlib.Path("gerbers.zip")
    bom_output = params.output_directory / pathlib.Path("bom.csv")
    pos_output = params.output_directory / pathlib.Path("pos.csv")

    produce_gerbers(params.pcb_file, gerber_output)
    produce_bom(params.sch_file, bom_output)
    produce_pos(params.rot_db, params.pcb_file, pos_output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Produce JLCpcb files from kicad project"
    )

    parser.add_argument("sch_file", type=pathlib.Path, help="kicad schematic file")
    parser.add_argument("pcb_file", type=pathlib.Path, help="kicad PCB file")
    parser.add_argument("rot_db", type=pathlib.Path, help="Rotation database CSV file")
    parser.add_argument(
        "output_directory", type=pathlib.Path, help="Output for the generated files"
    )

    params = parser.parse_args()
    main(params)
