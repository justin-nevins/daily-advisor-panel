# Project Log

## 2026-12-14 - do-stoic deployment retired (Plane LIFE-49)

Summary:
- The API deployment on do-stoic (157.230.167.214, systemd unit daily-advisor-panel, port 8001, Caddy site api.nevins.cloud) had no authentication on any route. It is retired: the systemd unit is stopped and disabled, the api.nevins.cloud site is removed from the Caddyfile, port 8001 stays in the firewall drop list (direct-port-block.service). The unit file and /opt/daily-advisor-panel are left in place.
- The deployed code was branch feature/command-center (src/main.py, src/api/proton.py, src/services/proton_service.py, web/app.py identical by md5). The deployment notes in that branch's CLAUDE-INSTRUCTIONS.md are out of date.
- Callers found: none active. All 37,988 requests in the service journal (2026-09-08 to 2026-12-08) arrived through Caddy; none hit port 8001 directly. No reference in n8n workflows, clawdbot, rosie, or the running nevins.cloud dashboard code. Only references: /opt/nevins-cloud/frontend/.env (VITE_DAP_API_URL, December 2025 build, no running container) and one line in the personal-command-center structure document.
- Outside use: all 88 non-404 calls to /consult and /api/proton were made 2026-12-08 02:04 to 02:05 UTC during the attack recorded in LIFE-48: 15 Proton drafts generated, 8 Proton message reads failed with 500 (Bridge signed out), about 30 paid consults answered 200. Query text was not logged; sessions were held in process memory only and the service restarted 2026-12-13.
- Railway deployment (web UI with ACCESS_PASSWORD) is not affected by this change.

Commands run (on do-stoic): cp Caddyfile backup to /root/Caddyfile.pre-LIFE-49-2026-12-14; removed the api.nevins.cloud block; caddy validate; caddy reload; systemctl disable --now daily-advisor-panel.service. Verified: nothing listens on 8001; https://api.nevins.cloud no longer answers; n8n.obsidianvoice.ai and clients.nevins.cloud still answer 200.

Undo: cp /root/Caddyfile.pre-LIFE-49-2026-12-14 /opt/n8n-docker-caddy/caddy_config/Caddyfile; docker exec n8n-docker-caddy-caddy-1 caddy reload --config /etc/caddy/Caddyfile; systemctl enable --now daily-advisor-panel.service. Do not undo without adding authentication to every route first.

Open issues:
- Proton Bridge on do-stoic runs but is signed out; signing it in is no longer needed for this API.
- feature/command-center CLAUDE-INSTRUCTIONS.md still describes the do-stoic deployment as live.
