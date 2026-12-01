#!/usr/bin/env python3
"""Serve class names, skill averages, and skill-cluster groups."""

import os
import sys
from pathlib import Path

import psycopg2
from flask import Flask, jsonify, send_from_directory

ROOT = Path(__file__).resolve().parent
ENV_PATH = ROOT / ".env"
# assignment_rules imports cluster_model as a sibling module, not a package.
sys.path.insert(0, str(ROOT / "model"))

from assignment_rules import assign_groups
from cluster_model import CENTROIDS

SKILLS = (
    ("skill_programming", "Programming"),
    ("skill_data_stats", "Data & Stats"),
    ("skill_frontend_design", "Frontend Design"),
    ("skill_business_pitch", "Business Pitch"),
)
N_GROUPS = 8

app = Flask(__name__, static_folder=None)
FRONTEND_DIST = ROOT / "frontend" / "dist"


def load_env(path: Path) -> None:
    if os.environ.get("DATABASE_URL"):
        return
    if not path.exists():
        sys.exit(f"DATABASE_URL is unset and {path} does not exist")
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def query_class():
    skill_avgs = ", ".join(
        f"ROUND(AVG({column})::numeric, 2)" for column, _label in SKILLS
    )
    with psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=30) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT name FROM students ORDER BY name")
            names = [row[0] for row in cur.fetchall()]
            cur.execute(f"SELECT {skill_avgs} FROM students")
            row = cur.fetchone()
    averages = []
    for (_column, label), value in zip(SKILLS, row):
        averages.append({
            "label": label,
            "average": None if value is None else float(value),
        })
    return {"names": names, "averages": averages}


def query_groups():
    with psycopg2.connect(os.environ["DATABASE_URL"], connect_timeout=30) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT netid, name, skill_programming, skill_data_stats,
                       skill_frontend_design, skill_business_pitch
                FROM students
                """
            )
            rows = cur.fetchall()

    students = []
    names_by_id = {}
    for netid, name, *skills in rows:
        students.append({
            "id": netid,
            "skill_programming": skills[0],
            "skill_data_stats": skills[1],
            "skill_frontend_design": skills[2],
            "skill_business_pitch": skills[3],
        })
        names_by_id[netid] = name

    assignments = assign_groups(students, n_groups=N_GROUPS)
    cluster_labels = sorted({row["cluster"] for row in assignments})

    groups = []
    missing = 0
    for group in range(1, N_GROUPS + 1):
        members = [row for row in assignments if row["group"] == group]
        counts = {str(cluster): 0 for cluster in cluster_labels}
        for row in members:
            counts[str(row["cluster"])] += 1
        if any(count == 0 for count in counts.values()):
            missing += 1
        groups.append({
            "group": group,
            "members": [names_by_id[row["id"]] for row in members],
            "cluster_counts": counts,
        })

    clusters = []
    for cluster in cluster_labels:
        clusters.append({
            "cluster": cluster,
            "students": sum(1 for row in assignments if row["cluster"] == cluster),
            "centroid": list(CENTROIDS[cluster]),
        })

    return {
        "n_groups": N_GROUPS,
        "groups": groups,
        "clusters": clusters,
        "groups_missing_a_cluster": missing,
    }


@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIST, "index.html")


@app.get("/assets/<path:filename>")
def frontend_asset(filename):
    return send_from_directory(FRONTEND_DIST / "assets", filename)


@app.get("/api/class")
def class_summary():
    try:
        return jsonify(query_class())
    except psycopg2.Error:
        return jsonify({"error": "Could not load class data"}), 500


@app.get("/api/groups")
def groups():
    try:
        return jsonify(query_groups())
    except psycopg2.Error:
        return jsonify({"error": "Could not load class data"}), 500


load_env(ENV_PATH)
if not os.environ.get("DATABASE_URL"):
    sys.exit("DATABASE_URL is unset")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050)
