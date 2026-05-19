---
name: api-gateway
description: |
  Connect to 100+ APIs (Google Workspace, Microsoft 365, GitHub, Notion, Slack, Airtable, HubSpot, etc.) with managed OAuth.
  Use this skill when users want to interact with external services.
  Security: The MATON_API_KEY authenticates with Maton.ai but grants NO access to third-party services by itself. Each service requires explicit OAuth authorization by the user through Maton's connect flow. Access is strictly scoped to connections the user has authorized. Provided by Maton (https://maton.ai).
compatibility: Requires network access and valid Maton API key
metadata:
  author: maton
  version: "1.0"
  clawdbot:
    emoji: 🧠
    homepage: "https://maton.ai"
    requires:
      env:
        - MATON_API_KEY
---

# API Gateway

Passthrough proxy for direct access to third-party APIs using managed OAuth connections, provided by [Maton](https://maton.ai). The API gateway lets you call native API endpoints directly.

## Quick Start

```bash
# Native Slack API call
python <<'EOF'
import urllib.request, os, json
data = json.dumps({'channel': 'C0123456', 'text': 'Hello from gateway!'}).encode()
req = urllib.request.Request('https://gateway.maton.ai/slack/api/chat.postMessage', data=data, method='POST')
req.add_header('Authorization', f'Bearer {os.environ["MATON_API_KEY"]}')
req.add_header('Content-Type', 'application/json')
print(json.dumps(json.load(urllib.request.urlopen(req)), indent=2))
EOF
```


## Base URL

```
https://gateway.maton.ai/{app}/{native-api-path}
```

Replace `{app}` with the service name and `{native-api-path}` with the actual API endpoint path.

IMPORTANT: The URL path MUST start with the connection's app name (eg. `/google-mail/...`). This prefix tells the gateway which app connection to use. For example, the native Gmail API path starts with `gmail/v1/`, so full paths look like `/google-mail/gmail/v1/users/me/messages`.

## Authentication

All requests require the Maton API key in the Authorization header:

```
Authorization: Bearer $MATON_API_KEY
```

The API gateway automatically injects the appropriate OAuth token for the target service.

**Environment Variable:** You can set your API key as the `MATON_API_KEY` environment variable:

```bash
export MATON_API_KEY="YOUR_API_KEY"
```

## Getting Your API Key

1. Sign in or create an account at [maton.ai](https://maton.ai)
2. Go to [maton.ai/settings](https://maton.ai/settings)
3. Click the copy button on the right side of API Key section to copy it

## Connection Management

Connection management uses a separate base URL: `https://ctrl.maton.ai`

### List Connections

```bash
python <<'EOF'
import urllib.request, os, json
req = urllib.request.Request('https://ctrl.maton.ai/connections?app=slack&status=ACTIVE')
req.add_header('Authorization', f'Bearer {os.environ["MATON_API_KEY"]}')
print(json.dumps(json.load(urllib.request.urlopen(req)), indent=2))
EOF
```

**Query Parameters (optional):**
- `app` - Filter by service name (e.g., `slack`, `hubspot`, `salesforce`)
- `status` - Filter by connection status (`ACTIVE`, `PENDING`, `FAILED`)

**Response:**
```json
{
  "connections": [
    {
      "connection_id": "{connection_id}",
      "status": "ACTIVE",
      "creation_time": "2025-12-08T07:20:53.488460Z",
      "last_updated_time": "2026-01-31T20:03:32.593153Z",
      "url": "https://connect.maton.ai/?session_token=5e9...",
      "app": "slack",
      "method": "OAUTH2",
      "metadata": {}
    }
  ]
}
```

### Create Connection

```bash
python <<'EOF'
import urllib.request, os, json
data = json.dumps({'app': 'slack'}).encode()
req = urllib.request.Request('https://ctrl.maton.ai/connections', data=data, method='POST')
req.add_header('Authorization', f'Bearer {os.environ["MATON_API_KEY"]}')
req.add_header('Content-Type', 'application/json')
print(json.dumps(json.load(urllib.request.urlopen(req)), indent=2))
EOF
```

**Request Body:**
- `app` (required) - Service name (e.g., `slack`, `notion`)
- `method` (optional) - Connection method (`API_KEY`, `BASIC`, `OAUTH1`, `OAUTH2`, `MCP`)

### Get Connection

```bash
python <<'EOF'
import urllib.request, os, json
req = urllib.request.Request('https://ctrl.maton.ai/connections/{connection_id}')
req.add_header('Authorization', f'Bearer {os.environ["MATON_API_KEY"]}')
print(json.dumps(json.load(urllib.request.urlopen(req)), indent=2))
EOF
```

**Response:**
```json
{
  "connection": {
    "connection_id": "{connection_id}",
    "status": "ACTIVE",
    "creation_time": "2025-12-08T07:20:53.488460Z",
    "last_updated_time": "2026-01-31T20:03:32.593153Z",
    "url": "https://connect.maton.ai/?session_token=5e9...",
    "app": "slack",
    "metadata": {}
  }
}
```

Open the returned URL in a browser to complete OAuth.

### Delete Connection

```bash
python <<'EOF'
import urllib.request, os, json
req = urllib.request.Request('https://ctrl.maton.ai/connections/{connection_id}', method='DELETE')
req.add_header('Authorization', f'Bearer {os.environ["MATON_API_KEY"]}')
print(json.dumps(json.load(urllib.request.urlopen(req)), indent=2))
EOF
```

### Specifying Connection

If you have multiple connections for the same app, you can specify which connection to use by adding the `Maton-Connection` header with the connection ID:

```bash
python <<'EOF'
import urllib.request, os, json
data = json.dumps({'channel': 'C0123456', 'text': 'Hello!'}).encode()
req = urllib.request.Request('https://gateway.maton.ai/slack/api/chat.postMessage', data=data, method='POST')
req.add_header('Authorization', f'Bearer {os.environ["MATON_API_KEY"]}')
req.add_header('Content-Type', 'application/json')
req.add_header('Maton-Connection', '{connection_id}')
print(json.dumps(json.load(urllib.request.urlopen(req)), indent=2))
EOF
```

If omitted, the gateway uses the default (oldest) active connection for that app.

## Supported Services

| Service | App Name | Base URL Proxied |
|---------|----------|------------------|
| ActiveCampaign | `active-campaign` | `{account}.api-us1.com` |
| Acuity Scheduling | `acuity-scheduling` | `acuityscheduling.com` |
| Airtable | `airtable` | `api.airtable.com` |
| Apify | `apify` | `api.apify.com` |
| Apollo | `apollo` | `api.apollo.io` |
| Asana | `asana` | `app.asana.com` |
| Attio | `attio` | `api.attio.com` |
| Basecamp | `basecamp` | `3.basecampapi.com` |
| Baserow | `baserow` | `api.baserow.io` |
| beehiiv | `beehiiv` | `api.beehiiv.com` |
| Box | `box` | `api.box.com` |
| Brevo | `brevo` | `api.brevo.com` |
| Brave Search | `brave-search` | `api.search.brave.com` |
| Buffer | `buffer` | `api.buffer.com` |
| Calendly | `calendly` | `api.calendly.com` |
| Cal.com | `cal-com` | `api.cal.com` |
| CallRail | `callrail` | `api.callrail.com` |
| Chargebee | `chargebee` | `{subdomain}.chargebee.com` |
| ClickFunnels | `clickfunnels` | `{subdomain}.myclickfunnels.com` |
| ClickSend | `clicksend` | `rest.clicksend.com` |
| ClickUp | `clickup` | `api.clickup.com` |
| Clio | `clio` | `app.clio.com` |
| Clockify | `clockify` | `api.clockify.me` |
| Coda | `coda` | `coda.io` |
| Confluence | `confluence` | `api.atlassian.com` |
| CompanyCam | `companycam` | `api.companycam.com` |
| Cognito Forms | `cognito-forms` | `www.cognitoforms.com` |
| Constant Contact | `constant-contact` | `api.cc.email` |
| Dropbox | `dropbox` | `api.dropboxapi.com` |
| Dropbox Business | `dropbox-business` | `api.dropboxapi.com` |
| ElevenLabs | `elevenlabs` | `api.elevenlabs.io` |
| Eventbrite | `eventbrite` | `www.eventbriteapi.com` |
| Exa | `exa` | `api.exa.ai` |
| fal.ai | `fal-ai` | `queue.fal.run` |
| Fathom | `fathom` | `api.fathom.ai` |
| Firecrawl | `firecrawl` | `api.firecrawl.dev` |
| Firebase | `firebase` | `firebase.googleapis.com` |
| Fireflies | `fireflies` | `api.fireflies.ai` |
| Front | `front` | `api2.frontapp.com` |
| GetResponse | `getresponse` | `api.getresponse.com` |
| Grafana | `grafana` | User's Grafana instance |
| GitHub | `github` | `api.github.com` |
| Gumroad | `gumroad` | `api.gumroad.com` |
| Granola MCP | `granola` | `mcp.granola.ai` |
| Google Ads | `google-ads` | `googleads.googleapis.com` |
| Google BigQuery | `google-bigquery` | `bigquery.googleapis.com` |
| Google Analytics Admin | `google-analytics-admin` | `analyticsadmin.googleapis.com` |
| Google Analytics Data | `google-analytics-data` | `analyticsdata.googleapis.com` |
| Google Calendar | `google-calendar` | `www.googleapis.com` |
| Google Classroom | `google-classroom` | `classroom.googleapis.com` |
| Google Contacts | `google-contacts` | `people.googleapis.com` |
| Google Docs | `google-docs` | `docs.googleapis.com` |
| Google Drive | `google-drive` | `www.googleapis.com` |
| Google Forms | `google-forms` | `forms.googleapis.com` |
| Gmail | `google-mail` | `gmail.googleapis.com` |
| Google Merchant | `google-merchant` | `merchantapi.googleapis.com` |
| Google Meet | `google-meet` | `meet.googleapis.com` |
| Google Play | `google-play` | `androidpublisher.googleapis.com` |
| Google Search Console | `google-search-console` | `www.googleapis.com` |
| Google Sheets | `google-sheets` | `sheets.googleapis.com` |
| Google Slides | `google-slides` | `slides.googleapis.com` |
| Google Tasks | `google-tasks` | `tasks.googleapis.com` |
| Google Workspace Admin | `google-workspace-admin` | `admin.googleapis.com` |
| Google Workspace Events | `google-workspace-events` | `workspaceevents.googleapis.com` |
| Gumroad | `gumroad` | `api.gumroad.com` |
| HubSpot | `hubspot` | `api.hubapi.com` |
| Intercom | `intercom` | `api.intercom.io` |
| Jira | `jira` | `api.atlassian.com` |
| Klaviyo | `klaviyo` | `a.klaviyo.com` |
| Linear | `linear` | `api.linear.app` |
| LinkedIn | `linkedin` | `api.linkedin.com` |
| Mailchimp | `mailchimp` | `{dc}.api.mailchimp.com` |
| Make | `make` | `{us1}.make.com` |
| Mailgun | `mailgun` | `api.mailgun.net` |
| Microsoft 365 | `microsoft-365` | `graph.microsoft.com` |
| Monday | `monday` | `api.monday.com` |
| Notion | `notion` | `api.notion.com` |
| OpenAI | `openai` | `api.openai.com` |
| Pipedrive | `pipedrive` | `api.pipedrive.com` |
| QuickBooks | `quickbooks` | `sandbox-quickbooks.api.intuit.com` |
| Reddit | `reddit` | `oauth.reddit.com` |
| Salesforce | `salesforce` | `{instance}.salesforce.com` |
| SendGrid | `sendgrid` | `api.sendgrid.com` |
| Shopify | `shopify` | `{shop}.myshopify.com` |
| Slack | `slack` | `slack.com` |
| Stripe | `stripe` | `api.stripe.com` |
| SurveyMonkey | `surveymonkey` | `api.surveymonkey.com` |
| Todoist | `todoist` | `api.todoist.com` |
| Trello | `trello` | `api.trello.com` |
| Twilio | `twilio` | `api.twilio.com` |
| Typeform | `typeform` | `api.typeform.com` |
| Webflow | `webflow` | `api.webflow.com` |
| WordPress.com | `wordpress` | `public-api.wordpress.com` |
| Xero | `xero` | `api.xero.com` |
| YouTube | `youtube` | `youtube.googleapis.com` |
| Zendesk | `zendesk` | `{subdomain}.zendesk.com` |
| Zoho CRM | `zoho-crm` | `www.zohoapis.com` |
| Zoho Books | `zoho-books` | `www.zohoapis.com` |
| Zoho Mail | `zoho-mail` | `mail.zohoapis.com` |
| Zoho People | `zoho-people` | `people.zohoapis.com` |
| Zoho Projects | `zoho-projects` | `projectsapi.zoho.com` |
| Zoho Recruit | `zoho-recruit` | `recruit.zohoapis.com` |
| Zoho Inventory | `zoho-inventory` | `inventory.zohoapis.com` |
| Zoho Desk | `zoho-desk` | `desk.zohoapis.com` |
| Zoho Analytics | `zoho-analytics` | `analyticsapi.zoho.com` |
| Zoho Expense | `zoho-expense` | `expense.zohoapis.com` |
| Zoho Sign | `zoho-sign` | `sign.zohoapis.com` |
| Zoho Creator | `zoho-creator` | `creator.zohoapis.com` |
| Zoho WorkDrive | `zoho-workdrive` | `workdrive.zohoapis.com` |
| Zoho Forms | `zoho-forms` | `forms.zohoapis.com` |
| Zoho Meeting | `zoho-meeting` | `meeting.zohoapis.com` |
| Zoho Show | `zoho-show` | `show.zohoapis.com` |
| Zoho Sites | `zoho-sites` | `sites.zohoapis.com` |
| Zoho Social | `zoho-social` | `social.zohoapis.com` |
| Zoho Survey | `zoho-survey` | `survey.zohoapis.com` |
| Zoho Backstage | `zoho-backstage` | `backstage.zohoapis.com` |
| Zoho Catalyst | `zoho-catalyst` | `catalyst.zohoapis.com` |
| Zoho Cliq | `zoho-cliq` | `cliq.zohoapis.com` |
| Zoho CRM Plus | `zoho-crm-plus` | `crmplus.zohoapis.com` |
| Zoho One | `zoho-one` | `one.zohoapis.com` |
| Zoho Bigin | `zoho-bigin` | `bigin.zohoapis.com` |
| Zoho Campaigns | `zoho-campaigns` | `campaigns.zohoapis.com` |
| Zoho Checkout | `zoho-checkout` | `checkout.zohoapis.com` |
| Zoho Commerce | `zoho-commerce` | `commerce.zohoapis.com` |
| Zoho Contracts | `zoho-contracts` | `contracts.zohoapis.com` |
| Zoho Deluge | `zoho-deluge` | `deluge.zohoapis.com` |
| Zoho Flow | `zoho-flow` | `flow.zohoapis.com` |
| Zoho FSM | `zoho-fsm` | `fsm.zohoapis.com` |
| Zoho Lens | `zoho-lens` | `lens.zohoapis.com` |
| Zoho MarketingHub | `zoho-marketinghub` | `marketinghub.zohoapis.com` |
| Zoho PageSense | `zoho-pagesense` | `pagesense.zohoapis.com` |
| Zoho Payroll | `zoho-payroll` | `payroll.zohoapis.com` |
| Zoho Qntrl | `zoho-qntrl` | `qntrl.zohoapis.com` |
| Zoho Sprints | `zoho-sprints` | `sprints.zohoapis.com` |
| Zoho Subscriptions | `zoho-subscriptions` | `subscriptions.zohoapis.com` |
| Zoho Vault | `zoho-vault` | `vault.zohoapis.com` |
| Zoho Writer | `zoho-writer` | `writer.zohoapis.com` |
| Zoho ZeptoMail | `zoho-zeptomail` | `zeptomail.zohoapis.com` |
| Zoho Bookings | `zoho-bookings` | `bookings.zohoapis.com` |
| Zoho Assist | `zoho-assist` | `assist.zohoapis.com` |
| Zoho Notebook | `zoho-notebook` | `notebook.zohoapis.com` |
| Zoholearn | `zoholearn` | `learn.zohoapis.com` |
| Zoho TeamInbox | `zoho-teaminbox` | `teaminbox.zohoapis.com` |
| Zoho BugTracker | `zoho-bugtracker` | `bugtracker.zohoapis.com` |
| Zoho Connect | `zoho-connect` | `connect.zohoapis.com` |
| Zoho DataPrep | `zoho-dataprep` | `dataprep.zohoapis.com` |
| Zoho Directory | `zoho-directory` | `directory.zohoapis.com` |
| Zoho Invoice | `zoho-invoice` | `invoice.zohoapis.com` |
| Zoho Mail | `zoho-mail` | `mail.zohoapis.com` |
| Zoho Motivator | `zoho-motivator` | `motivator.zohoapis.com` |
| Zoho Patch | `zoho-patch` | `patch.zohoapis.com` |
| Zoho Payroll | `zoho-payroll` | `payroll.zohoapis.com` |
| Zoho Pulse | `zoho-pulse` | `pulse.zohoapis.com` |
| Zoho Remote | `zoho-remote` | `remote.zohoapis.com` |
| Zoho SalesInbox | `zoho-salesinbox` | `salesinbox.zohoapis.com` |
| Zoho Shifts | `zoho-shifts` | `shifts.zohoapis.com` |
| Zoho Vault | `zoho-vault` | `vault.zohoapis.com` |
| Zoho Webinar | `zoho-webinar` | `webinar.zohoapis.com` |
| Zoho Workplace | `zoho-workplace` | `workplace.zohoapis.com` |
| Zoom | `zoom` | `api.zoom.us` |
