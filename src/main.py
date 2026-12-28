"""Step 4: build the dependency graph and simulate an outage."""
import sqlite3
import sys
from pathlib import Path

import networkx as nx
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
RESULT_COLUMNS = ["failed_provider", "bank", "vendor", "service",
                  "impact_status", "source_url"]


def load_tables():
    connection = sqlite3.connect(DATA / "shadowchain.db")
    try:
        return (pd.read_sql("SELECT * FROM bank_vendor", connection),
                pd.read_sql("SELECT * FROM vendor_provider", connection))
    finally:
        connection.close()


def build_graph(providers):
    graph = nx.DiGraph()
    for row in providers.itertuples():
        deployment = (row.bank, row.vendor, row.service)
        graph.add_edge(row.bank, deployment)
        graph.add_edge(deployment, row.provider, source=row.source_url)
    return graph


def simulate_outage(failed):
    graph = build_graph(load_tables()[1])
    results = []
    if failed in graph:
        for deployment in graph.predecessors(failed):
            bank, vendor, service = deployment
            results.append([failed, bank, vendor, service,
                            "Potentially Affected",
                            graph[deployment][failed]["source"]])
    return pd.DataFrame(results, columns=RESULT_COLUMNS)


if __name__ == "__main__":
    failed = " ".join(sys.argv[1:]) or "AWS"
    affected = simulate_outage(failed)
    print(f"Simulated outage: {failed}")
    for row in affected.itertuples():
        print(f"- {row.bank}: {row.service} (via {row.vendor})")
    print("Potentially affected services:", len(affected))
