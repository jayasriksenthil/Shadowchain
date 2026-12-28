from pathlib import Path

import networkx as nx
import pandas as pd
import sqlite3
DATA = Path(__file__).resolve().parent.parent / "data"

connection = sqlite3.connect(DATA / "shadowchain.db")
banks = pd.read_sql("SELECT * FROM bank_vendor", connection)
providers = pd.read_sql("SELECT * FROM vendor_provider", connection)
connection.close()
# Match each bank's service with the provider behind it
links = banks.merge(
    providers[["bank", "vendor", "service", "provider"]],
    on=["bank", "vendor", "service"],
    how="left",
).fillna({"provider": "Unknown"})

graph = nx.DiGraph()

for row in links.itertuples():
    # One node per deployment, so customers of a vendor don't get mixed up
    deployment = f"{row.vendor} | {row.bank} | {row.service}"
    graph.add_node(deployment, vendor=row.vendor)
    graph.add_edge(row.bank, deployment)
    graph.add_edge(deployment, row.provider)

for bank in links["bank"].unique():
    for deployment in graph.successors(bank):
        vendor = graph.nodes[deployment]["vendor"]
        for provider in graph.successors(deployment):
            print(f"{bank} -> {vendor} -> {provider}")

import sys

provider = " ".join(sys.argv[1:]) or "AWS"

print(f"\nSimulated outage: {provider}")

if provider not in graph:
    print("No links found for this provider.")
else:
    print("Potentially affected services:")
    # Follow the arrows backwards from the failed provider
    for deployment in graph.predecessors(provider):
        vendor, bank, service = deployment.split(" | ")
        print(f"- {bank}: {service} (via {vendor})")