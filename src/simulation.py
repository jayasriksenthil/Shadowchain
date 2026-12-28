
from pathlib import Path
import sqlite3
import networkx as nx
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"



def build_graph():

    connection = sqlite3.connect(
        DATA_DIR / "shadowchain.db"
    )

    try:
        banks = pd.read_sql(
            "SELECT * FROM bank_vendor",
            connection
        )

        providers = pd.read_sql(
            "SELECT * FROM vendor_provider",
            connection
        )

    finally:
        connection.close()

    # Match bank services with downstream providers
    links = banks.merge(
        providers[["bank", "vendor", "service", "provider"]],
        on=["bank", "vendor", "service"],
        how="left"
    )

    graph = nx.DiGraph()

    for row in links.itertuples():

        deployment = (
            f"{row.vendor} | {row.bank} | {row.service}"
        )

        graph.add_node(
            deployment,
            vendor=row.vendor,
            bank=row.bank,
            service=row.service
        )

        graph.add_edge(row.bank, deployment)

        # Do not create a fake provider node
        # when no downstream provider is documented.
        if pd.notna(row.provider) and str(row.provider).strip():
            graph.add_edge(deployment, row.provider)

    return graph, links



def simulate_outage(provider):

    graph, links = build_graph()

    results = []

    print(f"\nSimulated outage: {provider}")

    if provider not in graph:
        print("No links found for this provider.")

        return pd.DataFrame(
            columns=[
                "failed_provider",
                "bank",
                "vendor",
                "service",
                "impact_status"
            ]
        )



    deployments = graph.predecessors(provider)

    for deployment in list(deployments):

        # Retrieve deployment information
        node_data = graph.nodes[deployment]

        bank = node_data["bank"]
        vendor = node_data["vendor"]
        service = node_data["service"]

        results.append({
            "failed_provider": provider,
            "bank": bank,
            "vendor": vendor,
            "service": service,
            "impact_status": "Potentially Affected"
        })

        print(
            f"- {bank}: {service} (via {vendor})"
        )

    return pd.DataFrame(results)



if __name__ == "__main__":

    import sys

    provider = " ".join(sys.argv[1:]) or "AWS"

    affected = simulate_outage(provider)

    print("\nTotal potentially affected services:",
          len(affected))
