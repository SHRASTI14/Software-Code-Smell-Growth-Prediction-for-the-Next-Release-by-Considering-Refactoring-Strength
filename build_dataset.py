"""Build the code smell counts for each release from the smell labels.

Usage: python build_dataset.py --labels Input --out data/code_smell_counts.csv

The Input folder has one folder per code smell and one CSV file per release.
Each row of a file is one class or method with a TRUE or FALSE label.
The count is the number of rows with the label TRUE.
"""
import argparse
import csv
import re
from pathlib import Path

SMELLS = {
    "CC": "ComplexClass",
    "CDSP": "ClassDataShouldBePrivate",
    "GC": "GodClass",
    "LM": "LongMethod",
    "SC": "SpaghettiCode",
}
PROJECTS = {
    "ant": "Ant", "argouml": "ArgoUML", "cassandra": "Cassandra", "derby": "Derby",
    "eclipse": "Eclipse", "elasticsearch": "Elasticsearch", "hadoop": "Hadoop",
    "hsqldb": "HSQLDB", "incubating": "Incubating", "nutch": "Nutch", "qpid": "Qpid",
    "wicket": "Wicket", "xerces": "Xerces",
}
FIELDS = ["project", "release", *SMELLS]

# There are no God Class label files for ArgoUML. These counts come from the project CSV file.
ARGOUML_GOD_CLASS = {
    "0_12": 1, "0_14": 2, "0_18_1": 1, "0_20": 1, "0_22": 1, "0_24": 1, "0_26": 1,
    "0_30": 0, "0_30_1": 0, "0_30_2": 0, "0_32_1": 0, "0_32_2": 0, "0_34": 0,
}
# The label file for Ant 1.6.0 marks 36 classes, and most of them have no public attributes.
# The count of 5 comes from the project CSV file.
CORRECTIONS = {("Ant", "1.6.0", "CDSP"): 5}


def release_label(text):
    prefixes = r"^(rel-|release-|VERSION_|cassandra-|wicket-|Xerces-)"
    while re.match(prefixes, text):
        text = re.sub(prefixes, "", text)
    return text.replace("-incubating", "")


def version_key(label):
    return tuple(int(n) for n in re.findall(r"\d+", label))


def count_labels(path):
    count = 0
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        for row in list(csv.reader(f))[1:]:
            labels = [c.strip().upper() for c in row if c.strip().upper() in ("TRUE", "FALSE")]
            if not any(c.strip() for c in row):
                continue
            if len(labels) != 1:
                raise ValueError(f"row without one label in {path}: {row}")
            count += labels[0] == "TRUE"
    return count


def missing_count(project, release, smell):
    if smell == "LM":
        return 0    # Long Method is set to 0 where there is no label file
    if project == "ArgoUML" and smell == "GC":
        return ARGOUML_GOD_CLASS[release]
    raise FileNotFoundError(f"no label file for {project} {release} {smell}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--labels", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    files = {}
    for smell, folder in SMELLS.items():
        for path in (args.labels / folder).glob("*.csv"):
            prefix, rest = path.stem.split("-", 1)
            files[PROJECTS[prefix], release_label(rest), smell] = path

    rows = []
    for project in PROJECTS.values():
        releases = sorted({r for p, r, _ in files if p == project}, key=version_key)
        for release in releases:
            counts = {}
            for smell in SMELLS:
                key = (project, release, smell)
                if key in CORRECTIONS:
                    counts[smell] = CORRECTIONS[key]
                elif key in files:
                    counts[smell] = count_labels(files[key])
                else:
                    counts[smell] = missing_count(*key)
            rows.append([project, release, *counts.values()])

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(len(rows), "releases saved in", args.out)


if __name__ == "__main__":
    main()
