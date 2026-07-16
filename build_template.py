"""
IndiePlan — Notion Freelancer Client Manager Template Builder

Creates a complete workspace with 8 linked databases:
Clients → Projects → Tasks → Invoices + supporting DBs

Usage:
  1. Create a Notion integration: https://www.notion.so/my-integrations
  2. Share a blank page with your integration
  3. Get the page ID from the URL (https://notion.so/workspace/PAGE_ID)
  4. Set NOTION_API_KEY env var or pass via --token

  uv run python3 build_template.py --token ntn_... --page PAGE_ID
"""

import argparse, json, os, sys, time
from dataclasses import dataclass
from typing import Optional

try:
    import requests
except ImportError:
    os.system("uv pip install requests -q")
    import requests

NOTION_VERSION = "2022-06-28"

# ── Notion API helpers ──────────────────────────────────────────────────────

class NotionClient:
    def __init__(self, token: str):
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Notion-Version": NOTION_VERSION,
            "Content-Type": "application/json",
        }
        self.base = "https://api.notion.com/v1"

    def _request(self, method: str, path: str, data: dict = None) -> dict:
        url = f"{self.base}{path}"
        r = requests.request(method, url, headers=self.headers, json=data)
        if r.status_code >= 400:
            print(f"  ❌ {method} {path}: {r.status_code} - {r.text[:200]}")
            r.raise_for_status()
        return r.json()

    def create_database(self, parent_page_id: str, title: str, properties: dict) -> dict:
        """Create a database inside a parent page."""
        data = {
            "parent": {"type": "page_id", "page_id": parent_page_id},
            "title": [{"type": "text", "text": {"content": title}}],
            "properties": properties,
        }
        return self._request("POST", "/databases", data)

    def create_page_in_db(self, database_id: str, properties: dict) -> dict:
        """Create a page (row) in a database."""
        data = {
            "parent": {"database_id": database_id},
            "properties": properties,
        }
        return self._request("POST", "/pages", data)

    def update_page(self, page_id: str, properties: dict) -> dict:
        return self._request("PATCH", f"/pages/{page_id}", {"properties": properties})

    def get_database(self, database_id: str) -> dict:
        return self._request("GET", f"/databases/{database_id}")

    def query_database(self, database_id: str) -> dict:
        return self._request("POST", f"/databases/{database_id}/query")


# ── Property builders ───────────────────────────────────────────────────────

def title(text="Untitled"):
    return {"title": {}}

def rich_text(default=""):
    return {"rich_text": {}}

def number(format="number"):
    return {"number": {"format": format}}

def select(options: list):
    return {"select": {"options": [{"name": o, "color": "default"} for o in options]}}

def multi_select(options: list):
    colors = ["gray", "brown", "orange", "yellow", "green", "blue", "purple", "pink", "red"]
    opts = [{"name": o, "color": colors[i % len(colors)]} for i, o in enumerate(options)]
    return {"multi_select": {"options": opts}}

def date():
    return {"date": {}}

def email():
    return {"email": {}}

def phone():
    return {"phone_number": {}}

def url():
    return {"url": {}}

def relation(db_id: str):
    return {"relation": {"database_id": db_id, "type": "single_property", "single_property": {}}}

def rollup(relation_name: str, property_name: str, function: str = "sum"):
    return {
        "rollup": {
            "relation_property_name": relation_name,
            "rollup_property_name": property_name,
            "function": function,
        }
    }

def formula(template: str):
    return {"formula": {"expression": template}}

def checkbox(default=False):
    return {"checkbox": {}}

def status(options: list):
    return {"status": {"options": [{"name": o, "color": "default"} for o in options]}}


# ── Property value builders (for creating rows) ─────────────────────────────

def tv_title(text: str):
    return {"title": [{"type": "text", "text": {"content": text}}]}

def tv_text(text: str):
    return {"rich_text": [{"type": "text", "text": {"content": text}}]}

def tv_number(n):
    return {"number": n}

def tv_select(name: str):
    return {"select": {"name": name}}

def tv_multi_select(names: list):
    return {"multi_select": [{"name": n} for n in names]}

def tv_date(date_str: str):
    return {"date": {"start": date_str}}

def tv_email(e: str):
    return {"email": e}

def tv_phone(p: str):
    return {"phone_number": p}

def tv_url(u: str):
    return {"url": u}

def tv_relation(page_ids: list):
    return {"relation": [{"id": pid} for pid in page_ids]}

def tv_checkbox(val: bool):
    return {"checkbox": val}

def tv_status(name: str):
    return {"status": {"name": name}}


# ── Database schemas ─────────────────────────────────────────────────────────

CLIENTS_DB = {
    "Name": title(),
    "Company": rich_text(),
    "Email": email(),
    "Phone": phone(),
    "Website": url(),
    "Status": select(["Active", "Lead", "Past Client", "Archived"]),
    "Source": select(["Referral", "Upwork", "Website", "Cold Outreach", "Other"]),
    "Notes": rich_text(),
    "Tags": multi_select(["VIP", "Retainer", "Long-term", "One-off", "High Priority"]),
    "Created": date(),
}

PROJECTS_DB = {
    "Name": title(),
    "Status": status(["Not Started", "In Progress", "On Hold", "Completed", "Cancelled"]),
    "Budget": number(),
    "Deadline": date(),
    "Description": rich_text(),
    "Priority": select(["Low", "Medium", "High", "Urgent"]),
    "Tags": multi_select(["Design", "Development", "Consulting", "Marketing", "Writing"]),
    "Started": date(),
    "Completed": date(),
}

TASKS_DB = {
    "Name": title(),
    "Status": status(["To Do", "In Progress", "In Review", "Done"]),
    "Priority": select(["Low", "Medium", "High", "Urgent"]),
    "Due Date": date(),
    "Estimated Hours": number(),
    "Actual Hours": number(),
    "Description": rich_text(),
    "Tags": multi_select(["Design", "Dev", "Research", "Client Meeting", "Admin"]),
}

INVOICES_DB = {
    "Name": title(),
    "Status": status(["Draft", "Sent", "Paid", "Overdue", "Cancelled"]),
    "Amount": number(),
    "Amount Paid": number(),
    "Issued Date": date(),
    "Due Date": date(),
    "Paid Date": date(),
    "Notes": rich_text(),
    "Line Items": rich_text(),
}

EXPENSES_DB = {
    "Name": title(),
    "Amount": number(),
    "Category": select(["Software", "Subcontractor", "Travel", "Office", "Marketing", "Other"]),
    "Date": date(),
    "Notes": rich_text(),
    "Receipt URL": url(),
}

RESOURCES_DB = {
    "Name": title(),
    "Type": select(["Template", "Guide", "Tool", "Note", "Reference"]),
    "Tags": multi_select(["Business", "Design", "Dev", "Client", "Finance"]),
    "URL": url(),
    "Notes": rich_text(),
}

MEETINGS_DB = {
    "Name": title(),
    "Date": date(),
    "Type": select(["Call", "Video", "In-person", "Workshop"]),
    "Notes": rich_text(),
    "Action Items": rich_text(),
    "Follow-up": date(),
}


# ── Sample data ──────────────────────────────────────────────────────────────

SAMPLE_CLIENTS = [
    {"Name": "Acme Corp", "Company": "Acme Corporation", "Email": "sarah@acme.com", "Phone": "+62 811 2345 678", "Status": "Active", "Source": "Referral", "Tags": ["VIP", "Long-term"], "Created": "2026-01-15"},
    {"Name": "Bright Studio", "Company": "Bright Creative Studio", "Email": "mike@bright.studio", "Phone": "+62 812 3456 789", "Status": "Active", "Source": "Website", "Tags": ["Retainer"], "Created": "2026-02-20"},
    {"Name": "Summit Ventures", "Company": "Summit Ventures Ltd", "Email": "anna@summit.io", "Status": "Lead", "Source": "Referral", "Tags": ["High Priority"], "Created": "2026-03-10"},
    {"Name": "Nora Design Co", "Company": "Nora Design Co", "Email": "nora@noradesign.com", "Status": "Past Client", "Source": "Upwork", "Tags": ["One-off"], "Created": "2025-11-05"},
]

SAMPLE_PROJECTS = [
    {"Name": "Website Redesign", "Status": "In Progress", "Budget": 12000, "Deadline": "2026-06-30", "Priority": "High", "Tags": ["Design", "Development"], "Started": "2026-03-01", "client_idx": 0},
    {"Name": "Brand Identity Package", "Status": "Not Started", "Budget": 4500, "Deadline": "2026-05-15", "Priority": "Medium", "Tags": ["Design"], "Started": "2026-04-01", "client_idx": 1},
    {"Name": "Mobile App MVP", "Status": "In Progress", "Budget": 25000, "Deadline": "2026-08-01", "Priority": "Urgent", "Tags": ["Development"], "Started": "2026-01-10", "client_idx": 0},
    {"Name": "Social Media Campaign", "Status": "Completed", "Budget": 3000, "Deadline": "2026-02-28", "Priority": "Low", "Tags": ["Marketing"], "Started": "2026-01-15", "Completed": "2026-02-28", "client_idx": 3},
]


# ── Main builder ─────────────────────────────────────────────────────────────

def build_template(token: str, page_id: str):
    client = NotionClient(token)

    print(f"\n🚀 Building IndiePlan Freelancer Client Manager\n")
    print(f"   Target page: {page_id}")
    print(f"   {'.' * 40}\n")

    # Clean up: archive existing databases on this page
    print(f"  🧹 Cleaning existing content...")
    children = client._request("GET", f"/blocks/{page_id}/children")
    for block in children.get("results", []):
        if block.get("type") == "child_database":
            db_id = block["id"]
            client._request("PATCH", f"/databases/{db_id}", {"archived": True})
            print(f"    Archived: {block.get('child_database', {}).get('title', db_id[:8])}")
    print(f"  Done.\n")

    # Create databases
    dbs = {}

    schema_order = [
        ("🏢 Clients", CLIENTS_DB),
        ("📋 Projects", PROJECTS_DB),
        ("✅ Tasks", TASKS_DB),
        ("💰 Invoices", INVOICES_DB),
        ("📉 Expenses", EXPENSES_DB),
        ("📚 Resources", RESOURCES_DB),
        ("📅 Meetings", MEETINGS_DB),
    ]

    # First pass: create all databases with placeholder relations
    for title, schema in schema_order:
        print(f"  Creating {title}...", end=" ")
        db = client.create_database(page_id, title, schema)
        dbs[title] = db["id"]
        print(f"✅ {db['id'][:8]}...")

    # Update relations: add relation properties to link databases
    print(f"\n  🔗 Linking database relations...")

    relation_updates = {
        "📋 Projects": {"Client": "🏢 Clients"},
        "✅ Tasks": {"Project": "📋 Projects"},
        "💰 Invoices": {"Client": "🏢 Clients", "Project": "📋 Projects"},
        "📉 Expenses": {"Project": "📋 Projects"},
        "📅 Meetings": {"Client": "🏢 Clients", "Project": "📋 Projects"},
    }

    for db_name, relations in relation_updates.items():
        db_id = dbs[db_name]
        current = client.get_database(db_id)
        props = current.get("properties", {})

        for prop_name, target_name in relations.items():
            target_id = dbs[target_name]
            # Add relation property (new or update existing)
            props[prop_name] = {
                "relation": {"database_id": target_id, "type": "single_property", "single_property": {}},
                "name": prop_name,
            }

        # PATCH the database with updated properties
        data = {"properties": props}
        r = requests.patch(
            f"https://api.notion.com/v1/databases/{db_id}",
            headers=client.headers,
            json=data,
        )
        status = "✅" if r.status_code == 200 else f"❌ {r.status_code}"
        print(f"    {db_name} → {', '.join(relations.keys())}: {status}")

    # Seed sample data
    print(f"\n  📝 Seeding sample data...")

    # Create clients
    created_clients = {}
    for c in SAMPLE_CLIENTS:
        props = {
            "Name": tv_title(c["Name"]),
            "Company": tv_text(c["Company"]),
            "Email": tv_email(c["Email"]),
            "Phone": tv_phone(c.get("Phone")) if c.get("Phone") else {"phone_number": None},
            "Status": tv_select(c["Status"]),
            "Source": tv_select(c["Source"]),
            "Tags": tv_multi_select(c["Tags"]),
            "Created": tv_date(c["Created"]),
        }
        page = client.create_page_in_db(dbs["🏢 Clients"], props)
        created_clients[c["Name"]] = page["id"]
        print(f"    Client: {c['Name']}")

    # Create projects
    created_projects = {}
    for p in SAMPLE_PROJECTS:
        client_id = created_clients[list(created_clients.keys())[p["client_idx"]]]
        props = {
            "Name": tv_title(p["Name"]),
            "Client": tv_relation([client_id]),
            "Status": tv_status(p["Status"]),
            "Budget": tv_number(p["Budget"]),
            "Deadline": tv_date(p["Deadline"]),
            "Priority": tv_select(p["Priority"]),
            "Tags": tv_multi_select(p["Tags"]),
            "Started": tv_date(p["Started"]),
        }
        if "Completed" in p:
            props["Completed"] = tv_date(p["Completed"])
        page = client.create_page_in_db(dbs["📋 Projects"], props)
        created_projects[p["Name"]] = page["id"]
        print(f"    Project: {p['Name']}")

    # Create sample tasks
    sample_tasks = [
        ("Homepage design", "Website Redesign", "In Progress", "High", "2026-04-15", 16, ["Design"]),
        ("User research", "Mobile App MVP", "In Progress", "High", "2026-04-10", 24, ["Research"]),
        ("Brand guidelines doc", "Brand Identity Package", "To Do", "Medium", "2026-04-20", 8, ["Design"]),
        ("Set up CI/CD", "Mobile App MVP", "Done", "Medium", "2026-03-20", 4, ["Dev"]),
        ("Client presentation", "Website Redesign", "To Do", "Urgent", "2026-04-12", 4, ["Client Meeting"]),
    ]
    for name, proj_name, status_val, priority, due, hours, tags in sample_tasks:
        proj_id = created_projects.get(proj_name, list(created_projects.values())[0])
        props = {
            "Name": tv_title(name),
            "Project": tv_relation([proj_id]),
            "Status": tv_status(status_val),
            "Priority": tv_select(priority),
            "Due Date": tv_date(due),
            "Estimated Hours": tv_number(hours),
            "Tags": tv_multi_select(tags),
        }
        client.create_page_in_db(dbs["✅ Tasks"], props)

    # Create sample invoice
    first_client_id = list(created_clients.values())[0]
    first_proj_id = list(created_projects.values())[0]
    invoice_props = {
        "Name": tv_title("INV-001 — Website Redesign Deposit"),
        "Client": tv_relation([first_client_id]),
        "Project": tv_relation([first_proj_id]),
        "Status": tv_status("Paid"),
        "Amount": tv_number(6000),
        "Amount Paid": tv_number(6000),
        "Issued Date": tv_date("2026-03-01"),
        "Due Date": tv_date("2026-03-15"),
        "Paid Date": tv_date("2026-03-12"),
        "Line Items": tv_text("Website Redesign — 50% deposit"),
    }
    client.create_page_in_db(dbs["💰 Invoices"], invoice_props)

    print(f"\n{'=' * 50}")
    print(f"  ✅ Template built successfully!")
    print(f"\n  Databases created:")
    for name, db_id in dbs.items():
        print(f"    {name}: https://notion.so/{db_id.replace('-', '')}")
    print(f"\n  Next steps:")
    print(f"    1. Open the parent page in Notion")
    print(f"    2. Duplicate the template (top-right → Duplicate)")
    print(f"    3. Clear sample data and start using it")
    print(f"{'=' * 50}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build IndiePlan Notion Template")
    parser.add_argument("--token", help="Notion integration API token")
    parser.add_argument("--page", help="Parent page ID (from Notion URL)")
    args = parser.parse_args()

    token = args.token or os.getenv("NOTION_API_KEY")
    page = args.page or os.getenv("NOTION_PAGE_ID")

    if not token:
        print("❌ No API token provided. Set NOTION_API_KEY or pass --token")
        sys.exit(1)
    if not page:
        print("❌ No parent page ID provided. Set NOTION_PAGE_ID or pass --page")
        sys.exit(1)

    build_template(token, page)
