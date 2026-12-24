"""Unpack the read-only study archive for the capacity notebook."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent


def prepare():
    output = ROOT / 'overload_data'
    if output.is_dir():
        if not all((output / key).is_file() for key in ('analysis.json', 'study_plan.json')):
            raise FileExistsError(f"{output} is incomplete. Move it before restoring the archive.")
        return output

    with ZipFile(ROOT / 'data' / 'overload_runs.zip') as source, TemporaryDirectory(dir=ROOT) as work:
        for member in source.infolist():
            target = (Path(work) / member.filename).resolve()
            if not target.is_relative_to(Path(work)) or target.suffix not in {'.json', '.npz', '.txt'}:
                raise ValueError(f'Unexpected archive entry {member.filename}')
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(source.read(member))
        Path(work).rename(output)
    return output


if __name__ == '__main__':
    print(prepare())
