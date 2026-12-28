from pathlib import Path

import networkx as nx
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"

banks = pd.read_csv(DATA / "bank_vendor.csv")
providers = pd.read_csv(DATA / "vendor_provider.csv")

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