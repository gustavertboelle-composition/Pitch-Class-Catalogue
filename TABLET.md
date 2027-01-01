# Connect from Termux to Neo4j Desktop

The Windows laptop hosts the existing `neo4j` database. The tablet is a client. **Skip both scripts in `src/graph/scripts/`**. Never print or commit the contents of `.env`.

## Each session

1. Connect both devices to the same trusted home Wi-Fi or personal hotspot. Direct HTTP and Bolt traffic is unencrypted.
2. Keep the laptop awake and start the existing instance in Neo4j Desktop. The Windows firewall allows TCP 7474 and 7687 from the local IPv4 subnet on Private Wi-Fi only.
3. From the tablet repository root, run `source .venv/bin/activate` and use the analysis scripts. For a new clone, complete setup below first.

## First use or a network change

In Windows PowerShell, get the laptop name and current Wi-Fi IPv4 address.

```powershell
hostname
Get-NetIPAddress -InterfaceAlias Wi-Fi -AddressFamily IPv4 | Select-Object IPAddress
```

In Termux, replace `LAPTOP_NAME` with that hostname.

```bash
python -c "import socket; print(socket.gethostbyname('LAPTOP_NAME.local'))"
```

Use `LAPTOP_NAME.local` as `HOST` if it resolves to the laptop's Wi-Fi IP. Otherwise use that IP directly. On the tablet, `localhost` points to the tablet.

From the tablet repository root, run once with Python installed in Termux.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
umask 077
cp -n .env.example .env
chmod 600 .env
```

Edit the tablet's ignored `.env` locally. Replace `HOST` and use the existing database credentials. Shell variables override this file.

```dotenv
NEO4J_URI=bolt://HOST:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=replace_locally
```

## Verify without changing data

In Brave, open `http://HOST:7474/browser/` and connect to `bolt://HOST:7687`. In Termux, run this from the repository root and expect `1`.

```bash
python - <<'PY'
import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv(".env")
auth = (os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"])
with GraphDatabase.driver(os.environ["NEO4J_URI"], auth=auth) as driver:
    result = driver.execute_query("RETURN 1 AS ok", database_="neo4j", routing_="r")
    print(result.records[0]["ok"])
PY
```

If it times out, try the current IP in both URLs and `.env`. Check the connected network under Windows Settings → Network & Internet → Wi-Fi. Select Private only for a trusted network. If home Wi-Fi works but the hotspot fails, check whether it isolates connected devices. Keep the firewall and authentication enabled.
