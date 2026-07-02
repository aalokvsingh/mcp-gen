# MCP Inspector Internal Setup and Usage Guide

## 1. Purpose

This document explains how to run **MCP Inspector** as an internal office-network service using Docker Compose.

The goal is to allow users in the organization to open MCP Inspector from a browser and test their remote MCP servers over the network.

Example access URL:

```text
http://192.168.74.118:6274
```

---

## 2. Architecture

```text
Office Users
    |
    | Browser
    v
http://192.168.74.118:6274
    |
    v
MCP Inspector UI
Port: 6274
    |
    v
MCP Inspector Proxy
Port: 6277
    |
    v
Remote MCP Servers
/sse or /mcp endpoint
```

MCP Inspector has two main ports:

| Component       | Port | Purpose                    |
| --------------- | ---: | -------------------------- |
| Inspector UI    | 6274 | Browser-based UI           |
| Inspector Proxy | 6277 | Connects UI to MCP servers |

---

## 3. Important Security Note

This setup is intended only for **internal office-network testing**.

In this setup, proxy token authentication is disabled using:

```env
DANGEROUSLY_OMIT_AUTH=true
```

Because authentication is disabled, access must be restricted using firewall rules or network-level controls.

Recommended restrictions:

* Allow only office LAN/VPN users.
* Do not expose this service to the public internet.
* Do not allow unknown users to access port `6274` or `6277`.
* Prefer testing remote MCP servers using `SSE` or `Streamable HTTP`.
* Avoid testing `stdio` MCP servers from this shared Inspector service.

---

## 4. Prerequisites

The server/VM should have:

* Linux server or VM
* Docker installed
* Docker Compose plugin installed
* Network access from office users
* Network access to remote MCP servers

Check Docker:

```bash
docker --version
docker compose version
```

---

## 5. Create MCP Inspector Service Directory

```bash
sudo mkdir -p /opt/mcp-inspector
cd /opt/mcp-inspector
```

---

## 6. Create Docker Compose File

Create the file:

```bash
sudo vi docker-compose.yml
```

Add the following content:

```yaml
services:
  mcp-inspector:
    image: ghcr.io/modelcontextprotocol/inspector:latest
    container_name: mcp-inspector
    restart: unless-stopped

    ports:
      - "6274:6274"
      - "6277:6277"

    environment:
      HOST: "0.0.0.0"
      CLIENT_PORT: "6274"
      SERVER_PORT: "6277"

      # Do not auto-open browser in server environment
      MCP_AUTO_OPEN_ENABLED: "false"

      # Disable proxy authentication for internal testing only
      DANGEROUSLY_OMIT_AUTH: "true"

      # Replace this IP with your Inspector server IP
      MCP_PROXY_FULL_ADDRESS: "http://192.168.74.118:6277"

      # Replace this IP with your Inspector server IP
      ALLOWED_ORIGINS: "http://192.168.74.118:6274"
```

Update this IP according to your server:

```text
192.168.74.118
```

---

## 7. Start MCP Inspector

Run:

```bash
cd /opt/mcp-inspector
sudo docker compose up -d
```

Check running container:

```bash
sudo docker ps
```

Expected container name:

```text
mcp-inspector
```

---

## 8. Check Logs

```bash
sudo docker logs -f mcp-inspector
```

You should see logs showing that MCP Inspector UI and proxy server have started.

---

## 9. Access MCP Inspector from Browser

Open this URL from any machine in the office network:

```text
http://192.168.74.118:6274
```

Replace `192.168.74.118` with the actual IP of your MCP Inspector server.

Because authentication is disabled, users should not be asked for a proxy token.

---

## 10. Firewall Configuration

Because token authentication is disabled, restrict access to the office subnet.

Example for office subnet:

```text
10.10.0.0/16
```

Allow only office subnet:

```bash
sudo ufw allow from 10.10.0.0/16 to any port 6274 proto tcp
sudo ufw allow from 10.10.0.0/16 to any port 6277 proto tcp
```

Deny access from other networks:

```bash
sudo ufw deny 6274/tcp
sudo ufw deny 6277/tcp
```

Check firewall status:

```bash
sudo ufw status
```

If your organization uses another firewall, allow these ports only for internal users:

```text
6274/tcp
6277/tcp
```

---

## 11. How Users Can Test Remote MCP Servers

### 11.1 Test SSE MCP Server

If the remote MCP server exposes an SSE endpoint:

```text
http://remote-mcp-server-ip:8083/sse
```

In MCP Inspector UI:

```text
Transport: SSE
URL: http://remote-mcp-server-ip:8083/sse
```

Then click:

```text
Connect
```

---

### 11.2 Test Streamable HTTP MCP Server

If the remote MCP server exposes a Streamable HTTP endpoint:

```text
http://remote-mcp-server-ip:8083/mcp
```

In MCP Inspector UI:

```text
Transport: Streamable HTTP
URL: http://remote-mcp-server-ip:8083/mcp
```

Then click:

```text
Connect
```

---

### 11.3 Test MCP Server with Bearer Token

If the remote MCP server requires authentication:

```text
Authorization: Bearer <token>
```

In MCP Inspector UI, configure the Authorization header if available.

Example:

```text
Transport: Streamable HTTP
URL: http://10.10.30.25:8083/mcp
Authorization: Bearer eyJhbGciOi...
```

---

## 12. Common Usage Flow

```text
1. User opens MCP Inspector:
   http://192.168.74.118:6274

2. User selects transport:
   SSE or Streamable HTTP

3. User enters MCP server URL:
   http://remote-server-ip:8083/sse
   or
   http://remote-server-ip:8083/mcp

4. User clicks Connect.

5. User checks:
   - Tools
   - Resources
   - Prompts

6. User executes tools and validates responses.
```

---

## 13. Service Management Commands

### Stop Service

```bash
cd /opt/mcp-inspector
sudo docker compose down
```

### Start Service

```bash
cd /opt/mcp-inspector
sudo docker compose up -d
```

### Restart Service

```bash
cd /opt/mcp-inspector
sudo docker compose restart
```

### View Logs

```bash
sudo docker logs -f mcp-inspector
```

### Check Container

```bash
sudo docker ps
```

### Enter Container

```bash
sudo docker exec -it mcp-inspector sh
```

---

## 14. Update MCP Inspector Image

```bash
cd /opt/mcp-inspector
sudo docker compose pull
sudo docker compose up -d
```

Check logs after update:

```bash
sudo docker logs -f mcp-inspector
```

---

## 15. Troubleshooting

### Issue 1: Browser Cannot Open MCP Inspector

Check container:

```bash
sudo docker ps
```

Check logs:

```bash
sudo docker logs -f mcp-inspector
```

Check port:

```bash
sudo netstat -tulnp | grep 6274
```

or:

```bash
sudo ss -tulnp | grep 6274
```

---

### Issue 2: UI Opens but Cannot Connect to Proxy

Check proxy port:

```bash
sudo ss -tulnp | grep 6277
```

Check `MCP_PROXY_FULL_ADDRESS` in `docker-compose.yml`:

```yaml
MCP_PROXY_FULL_ADDRESS: "http://192.168.74.118:6277"
```

Make sure users can reach:

```text
http://192.168.74.118:6277
```

---

### Issue 3: Remote MCP Server Not Connecting

Check whether the Inspector VM can reach the remote MCP server:

```bash
curl http://remote-mcp-server-ip:8083/sse
```

or:

```bash
curl http://remote-mcp-server-ip:8083/mcp
```

Also verify:

* Correct transport selected
* Correct endpoint path
* Remote MCP server is running
* Firewall allows traffic from Inspector VM to remote MCP server
* Authentication header is provided if required

---

### Issue 4: Users Are Still Asked for Token

Check `docker-compose.yml` contains:

```yaml
DANGEROUSLY_OMIT_AUTH: "true"
```

Restart service:

```bash
cd /opt/mcp-inspector
sudo docker compose down
sudo docker compose up -d
```

Clear browser cache or open in private/incognito window.

---

## 16. Recommended Internal Policy

For organization testing, follow this policy:

| Area                  | Recommendation                      |
| --------------------- | ----------------------------------- |
| Access                | Office LAN/VPN only                 |
| Authentication        | Disabled only for internal testing  |
| Firewall              | Restrict to office subnet           |
| Remote server testing | Prefer SSE or Streamable HTTP       |
| Public exposure       | Not allowed                         |
| stdio testing         | Avoid on shared Inspector           |
| Logs                  | Monitor Docker and firewall logs    |
| Ownership             | Assign one team to maintain service |

---

## 17. Safer Alternative: Short Shared Token

If the organization later wants simple authentication, use a short shared token instead of disabling auth.

Example:

```yaml
environment:
  HOST: "0.0.0.0"
  CLIENT_PORT: "6274"
  SERVER_PORT: "6277"
  MCP_AUTO_OPEN_ENABLED: "false"
  MCP_PROXY_AUTH_TOKEN: "mcp-test"
  MCP_PROXY_FULL_ADDRESS: "http://192.168.74.118:6277"
  ALLOWED_ORIGINS: "http://192.168.74.118:6274"
```

Then users enter:

```text
mcp-test
```

This is safer than no authentication, while still easy for users.

---

## 18. Final Setup Summary

```text
MCP Inspector URL:
http://192.168.74.118:6274

UI Port:
6274

Proxy Port:
6277

Authentication:
Disabled for internal office testing

Recommended MCP server transports:
SSE
Streamable HTTP
```

Example remote MCP server URLs:

```text
http://10.10.30.25:8083/sse
http://10.10.30.25:8083/mcp
```
