# Portfolio content inventory

This is the complete Markdown content contract for the public portfolio. Keep it in sync with the homepage and case-study records before layout or content changes. Professional and earlier work remains anonymized. Verified personal product names may be public; private repository identifiers, code, personal records, actual travel/schedules, credentials and deployment configuration must never appear in public files.

## Profile
John Matthew Fonacier

Data Architecture & AI Orchestration

I design scalable data platforms and orchestrate AI-assisted workflows, turning complex data and processes into reliable, tested systems.

### Current focus
- Data platforms — Architecture · Fabric · Databricks
- AI orchestration — Multi-agent workflows · Quality gates
- Software & automation — Integrations · Reliable delivery

### Background

I lead data engineering delivery and specialize in Microsoft Fabric, Azure and Databricks, building scalable lakehouse architectures, reliable pipelines and data-quality frameworks. My work combines technical architecture with cross-functional delivery and governance. My current focus is AI orchestration and workflow automation, coordinating specialized agents, repository-based handoffs, scheduled execution and independent quality gates to deliver maintainable software and data solutions.

## Focus areas

### Data Architecture & Lakehouse Design
Medallion architecture design, Microsoft Fabric implementation, Databricks lakehouse buildouts, and data modeling for enterprise platforms.

### Data Pipeline Engineering
End-to-end ETL/ELT pipeline development using Azure Data Factory, Databricks, Microsoft Fabric Pipelines, and Apache Airflow across multi-cloud environments.

### AI & Workflow Automation
I automate workflows with n8n, Zapier and Power Automate. I use Codex, Claude (including Cowork) and ChatGPT to plan, build and review software.

### Data Quality & Observability
Configurable data quality frameworks covering accuracy, completeness, consistency, freshness, validity, and uniqueness — with alerting and dashboards.

### Analytics & Reporting
Power BI dashboard development, semantic model design, and self-serve analytics infrastructure for operational and executive reporting.

### Cloud & DevOps Consulting
Infrastructure-as-code with Terraform, CI/CD pipeline setup, cloud cost monitoring, and cloud migration support across Azure and AWS.

## Experience

### Data Engineering & AI Automation
IT Consulting | Oct 2024 – Present
- Coordinate specialized AI agents across personal and professional engineering initiatives, translating requirements into scoped tasks, repository handoffs, independent review and controlled releases.
- Design scheduled and on-demand automation workflows with clear ownership, checkpointing, regression tests, performance gates and human approval boundaries.
- Apply AI-assisted engineering to data-platform design, API integrations, pipeline troubleshooting, quality checks and technical documentation; prototype local-first software and productivity tools.

### Data Engineering Manager → Senior Data Engineer
Procter & Gamble | Sep 2020 – Oct 2024

#### Senior Data Engineer
Jan 2023 – Oct 2024
- Automated master data generation in Databricks with user approval workflows, improving data freshness and completeness to <1 day lag.
- Automated merchandiser allocation across product and store hierarchies in Databricks, with Salesforce integration for mobile visibility.
- Developed a configurable API Integrations tool in Databricks connecting to external partner APIs.

#### Technical Project Manager & Data Engineer
Oct 2021 – Dec 2022
- Implemented Scrum across development teams, increasing velocity by up to 30% and reducing duplicate work.
- Led development of a configurable Data Quality Tool in Databricks and Power BI, scaled to support over 200 data sources with email alerting via Logic Apps.
- Built a documentation-as-code API Wrapper for Azure DevOps Wiki and Alation Data Catalog.

#### Data Engineer
Sep 2020 – Sep 2021
- Led data pipeline development for APAC, Middle East, and Africa across Retail Executions and Supply Chain domains.
- Automated file transfers (JSON, Excel, CSV) from SFTP and APIs to SharePoint and ADLSv2 via Power Automate, with quality checks and archiving.
- Implemented Alation Data Catalog across Databricks workspaces, SQL Servers, and storage accounts — accelerating use case delivery and knowledge documentation.

### Cloud Engineer
Stratpoint Technologies | Dec 2019 – Aug 2020
- Part of the Cloud Center of Excellence (CCoE); onboarded teams to DevOps processes and supported cloud operations across internal and external partners.
- Developed backend of an AWS Cloud Cost Monitoring tool using AWS SDK for JavaScript; deployed high-availability environment using EKS.
- Implemented centralized logging using CloudWatch, CloudWatch Agent, and Papertrail; built CI/CD pipeline using GitLab.

### Cyber Security Analyst
SGV & Co. | Jun 2019 – Sep 2019
- Conducted passive reconnaissance and penetration testing on static and dynamic web applications.
- Set up a local SFTP server for penetration test extracts; automated data processing (flattening, joining, cleaning) using pandas.

### Software Developer & System Administrator
Integrated Open Source Solutions | Jan 2019 – Apr 2019
- Supported day-to-day infrastructure operations; provisioned dev environments and monitored system performance.
- Built automated scheduling and invoicing workflows integrating Calendly, Power Automate, Outlook, and Twilio for SMS notifications.

## Work Log and case studies

### Professional and earlier work

#### Marketing Automation & CRM Integration
2025–Dec 2026
Automated file handling and connected a data platform to a CRM for reporting and record updates.

Technologies: Microsoft Fabric, Power Automate, CRM Integration

Case-study route: `work/marketing-automation-crm-integration/`

**Problem statement**
Manual file handling and disconnected CRM records created repeated operational work and fragmented reporting.

**Solution**
Automated file-handling workflows and connected CRM information to a Microsoft Fabric reporting layer. Power Automate supports routine file-handling steps, and CRM integration supports reporting and record updates.

**Architecture**
1. Incoming files (Source documents); CRM (Records and activity)
2. Power Automate (Automated file handling); CRM integration (Exchange record data)
3. Fabric data platform (Ingest and organize)
4. Reporting dataset (Analysis-ready view); Record updates (Apply workflow changes)

Flow: Files and CRM information feed the Fabric platform. Reporting uses the resulting data, and supported record updates flow back to the CRM.
Scope: Simplified logical architecture; exact source interfaces and data direction are not asserted.

**Results / Impact (Qualitative outcome)**
Routine file handling moved into an automated workflow, and CRM information became available for reporting and supported record updates through the connected data platform.

Search description: Marketing automation and CRM integration connecting file handling, Microsoft Fabric reporting and supported record updates.
Logo references: powerautomate, fabric

#### Business Hours Scheduling
2025
Adding one day to a deferred event can land it on a holiday. I built an n8n workflow that checks business hours and holidays, then moves the event to the next valid business day at its original time.

Technologies: n8n, Scheduling

Case-study route: `work/business-hours-scheduling/`

**Problem statement**
Adding one day to a deferred event can put it on a weekend or holiday, or lose the event's intended time.

**Solution**
Built an n8n workflow that evaluates candidate dates against business-hours and holiday rules. It advances to a valid business day while retaining the original time of day.

**Architecture**
1. Deferred event (Original date and time)
2. n8n workflow (Calculate next candidate); Business calendar (Business days and holidays)
3. Valid business day? (Evaluate candidate)
4. Yes: reschedule (Retain original time); No: advance (Try the next day)

Flow: The no branch loops back to evaluate the next date; the yes branch returns the valid rescheduled event.
Scope: Logical decision flow; specific calendar source and timezone implementation are omitted.

**Results / Impact (Qualitative outcome)**
Deferred events can be moved to a valid business day without losing their original time of day, avoiding invalid weekend or holiday scheduling.

Search description: n8n business-hours scheduling that finds the next valid business day while preserving the event's original time.
Logo references: n8n

#### Calendar Automation
2025
Resolved missed invitations by automating calendar updates from a shared inbox.

Technologies: Power Automate, Microsoft 365

Case-study route: `work/calendar-automation/`

**Problem statement**
Invitations arriving in a shared inbox were easy to overlook, leaving calendars incomplete.

**Solution**
Automated calendar updates with Power Automate and Microsoft 365 so shared-inbox invitations are processed instead of manually copied to a calendar.

**Architecture**
1. Shared inbox (Incoming invitations)
2. Power Automate (Process the invitation)
3. Event details (Prepare scheduling information)
4. Microsoft 365 calendar (Apply update)
5. Calendar visibility (Updated appointments)

Flow: The shared inbox is the input; the calendar is the updated output.
Scope: High-level functional view; exact triggers and matching rules are omitted.

**Results / Impact (Qualitative outcome)**
Shared-inbox invitations are processed into calendar updates rather than requiring someone to copy each invitation manually, addressing the missed-invitation problem.

Search description: Microsoft 365 and Power Automate workflow that processes shared-inbox invitations into calendar updates.
Logo references: powerautomate

#### Data Platform Architecture
2024–Present
Designed lakehouse platforms and automated data lineage documentation for engineering teams.

Technologies: Microsoft Fabric, Data Governance

Case-study route: `work/data-platform-architecture/`

**Problem statement**
Fragmented datasets and unclear data dependencies made it harder for engineering teams to maintain reliable analytics.

**Solution**
Designed Microsoft Fabric lakehouse platforms and automated lineage documentation. The architecture separates raw ingestion, preparation and curated consumption so teams can understand data dependencies and use consistent datasets.

**Architecture**
1. Source systems (Files and applications)
2. Fabric ingestion (Load source data)
3. Raw layer (Retain source records)
4. Prepared layer (Clean and standardize)
5. Curated data (Consumption-ready datasets); Lineage documentation (Record dependencies)
6. Analytics (Use curated data)

Flow: Lineage describes data movement and transformation dependencies across the layers, rather than being an additional data-processing hop.
Scope: High-level medallion pattern; exact client topology and schemas are not asserted.

**Results / Impact (Qualitative outcome)**
The lakehouse architecture separates source ingestion, prepared data and consumption. Automated lineage documentation gives engineering teams a clearer view of data dependencies and how datasets are produced.

Search description: Microsoft Fabric lakehouse architecture separating ingestion, prepared data and analytical consumption, with automated data lineage.
Logo references: fabric

#### Pipeline Quality Checks
2024–Present
Built reusable tests for micro-batch pipelines to catch missing or inconsistent data before reporting.

Technologies: Microsoft Fabric, Unit Testing

Case-study route: `work/pipeline-quality-checks/`

**Problem statement**
A pipeline can complete while carrying missing or inconsistent data into downstream reporting.

**Solution**
Built reusable unit checks for Microsoft Fabric micro-batches to validate expected data behaviour. Checks help identify quality failures before reporting and give engineers a basis for investigation.

**Architecture**
1. Incoming micro-batch (Data and batch context)
2. Fabric transformation (Candidate output)
3. Reusable unit checks (Completeness and consistency)
4. Quality result (Pass or fail)
5. Pass: reporting (Validated output); Fail: review (Investigate inconsistency)

Flow: Failed checks return to investigation and correction. No automated quarantine or specific retry policy is assumed.
Scope: Conceptual quality-gate view; exact individual checks and thresholds are omitted.

**Results / Impact (Qualitative outcome)**
Reusable checks expose missing or inconsistent data before downstream reporting and provide an identifiable point for engineering investigation when a micro-batch fails validation.

Search description: Reusable micro-batch pipeline validation checks that surface missing or inconsistent data before downstream reporting.
Logo references: fabric

#### API Data Integration
2024–Present
Combined data from several applications in a single lakehouse for analysis.

Technologies: Microsoft Fabric, REST APIs

Case-study route: `work/api-data-integration/`

**Problem statement**
Data spread across application APIs made cross-system analysis difficult and repetitive.

**Solution**
Connected REST API sources to a common Microsoft Fabric lakehouse, consolidating application records for analysis. Source-specific ingestion and consistent data preparation reduce repeated downstream work.

**Architecture**
1. Application APIs (Multiple sources)
2. REST extraction (Retrieve source records)
3. Fabric ingestion (Load records)
4. Fabric Lakehouse (Shared destination)
5. Standardized datasets (Prepare related data)
6. Analytics (Cross-system view)

Flow: Multiple application feeds converge on a shared lakehouse and are prepared for analysis.
Scope: High-level architecture; no source-specific orchestration, credentials or exact schemas.

**Results / Impact (Qualitative outcome)**
Application data is consolidated into a common lakehouse, allowing cross-system analysis from prepared datasets rather than repeated separate source retrieval.

Search description: REST API data integration consolidating application data into a Microsoft Fabric lakehouse for cross-system analysis.
Logo references: fabric, fabriclakehouse

#### CRM Activity Reporting
2024–Present
Built a reporting dataset that brings together record changes and activity history.

Technologies: Python, pandas, CRM Automation

Case-study route: `work/crm-activity-reporting/`

**Problem statement**
Record changes and activity histories were spread across CRM data, making it difficult to assemble a consistent view of past activity.

**Solution**
Combined record-change and activity information into a reporting dataset using Python and pandas so the two types of information can be analysed together.

**Architecture**
1. Record changes (Change history); Activity history (Interactions and events)
2. Python / pandas (Align related records)
3. Reporting dataset (Unified history)
4. Analysis (Combined activity view)

Flow: Both data streams contribute to a consolidated reporting dataset.
Scope: Simplified logical view; CRM provider, joins, refresh cadence and destination are not specified.

**Results / Impact (Qualitative outcome)**
Record-change information and activity history are available for analysis in a consolidated reporting dataset, giving reporting users a combined view instead of separate history streams.

Search description: Python-powered CRM activity reporting that combines record changes and activity history into one analytical dataset.
Logo references: python, pandas

#### Operations Automation
2024
Replaced manual paperwork with a digital workflow for scheduling and invoicing.

Technologies: Power Automate, Process Automation

Case-study route: `work/operations-automation/`

**Problem statement**
Scheduling and invoicing depended on manual paperwork and repeated administrative steps.

**Solution**
Moved scheduling and invoicing into a digital workflow using Power Automate, connecting the administrative inputs and outputs to reduce manual handling.

**Architecture**
1. Administrative input (Scheduling and invoice information)
2. Power Automate (Coordinate digital workflow)
3. Scheduling output (Digital schedule step); Invoicing output (Digital invoice step)

Flow: A common digital workflow supports both scheduling and invoicing.
Scope: Simplified logical view; exact applications, triggers and approvals are omitted.

**Results / Impact (Qualitative outcome)**
Scheduling and invoicing steps moved from manual paperwork into a digital workflow, reducing the dependence on repeatedly handling the same administrative inputs by hand.

Search description: Power Automate digital workflow supporting scheduling and invoicing without repeated manual paperwork.
Logo references: powerautomate

#### AI-assisted Data Entry
2024
Automated the extraction of key details from enquiries to populate CRM records.

Technologies: NLP, AI Automation

Case-study route: `work/ai-assisted-data-entry/`

**Problem statement**
Enquiry details had to be read and entered into a CRM manually.

**Solution**
Automated extraction of key details from enquiries using NLP and AI-assisted automation, then used the resulting structured information to populate CRM records.

**Architecture**
1. Enquiry text (Unstructured input)
2. NLP extraction (Identify key details)
3. Structured fields (Prepare record information)
4. CRM record (Populate captured details)

Flow: Unstructured text becomes a structured CRM record; the specific extraction model and review mechanisms are not assumed.
Scope: Simplified logical view; model, provider, validation and confidence thresholds are omitted.

**Results / Impact (Qualitative outcome)**
Key details are extracted from enquiries and supplied as structured CRM fields, replacing the manual extraction and re-entry step covered by the workflow.

Search description: AI-assisted data entry using natural language processing to extract enquiry details into structured CRM fields.

#### Enterprise Data Pipelines
2020–2024
Built and maintained pipelines that combine files and API data in a lakehouse.

Technologies: Azure Data Factory, Databricks

Case-study route: `work/enterprise-data-pipelines/`

**Problem statement**
Files and APIs arrived in different forms and needed to be combined reliably for analytics.

**Solution**
Built and maintained data pipelines using Azure Data Factory and Databricks, combining file and API data in a lakehouse. Pipeline workflows supported preparation and quality checking before downstream use.

**Architecture**
1. Files (Structured and semi-structured data); APIs (Application source data)
2. Azure Data Factory (Coordinate data movement)
3. Databricks (Transform and prepare)
4. Lakehouse (Integrated datasets)
5. Analytics (Downstream consumption)

Flow: Multiple source types flow through pipeline coordination and processing to a common lakehouse.
Scope: Simplified logical view; exact deployment topology, transport and schedules are not asserted.

**Results / Impact (Qualitative outcome)**
Files and API data are brought into a common lakehouse through maintained pipelines, with preparation and quality checks supporting downstream analytical use.

Search description: Enterprise data pipelines using Azure Data Factory and Databricks to consolidate files and API data in a lakehouse.
Logo references: azuredatafactory, databricks

#### Text Classification
2019–2020
Built a pipeline that classifies short messages using machine learning.

Technologies: Python, scikit-learn

Case-study route: `work/text-classification/`

**Problem statement**
Short messages needed categorisation without repeatedly reviewing each message by hand.

**Solution**
Built a Python machine-learning pipeline using scikit-learn to turn text input into predicted categories.

**Architecture**
1. Short messages (Text input)
2. Text preparation (Model-ready representation)
3. scikit-learn classifier (Predict category)
4. Categorised records (Classification output)

Flow: The pipeline transforms text into model input and returns predicted categories.
Scope: Simplified logical view; model algorithm, features, training corpus and accuracy are unverified.

**Results / Impact (Qualitative outcome)**
Short messages can be processed into predicted categories by a machine-learning pipeline, providing an automated alternative to manually assigning each category.

Search description: Machine-learning text classification pipeline using Python and scikit-learn to categorize short messages.
Logo references: sklearn, python

#### Equipment Automation
2018–2019
Connected schedules to equipment controls through a mobile interface.

Technologies: IoT, REST API

Case-study route: `work/equipment-automation/`

**Problem statement**
Equipment controls needed to follow schedules from a mobile interface rather than relying only on manual actions.

**Solution**
Connected scheduling and equipment control through REST APIs and IoT integration so mobile-specified actions could drive equipment controls.

**Architecture**
1. Mobile interface (Configure or schedule)
2. Scheduling / control logic (Determine requested action)
3. REST API (Communicate control request)
4. Connected equipment (Execute control)

Flow: A mobile request flows through scheduling and the API to equipment control.
Scope: Simplified logical view; controller, low-level protocol, feedback and persistence are omitted.

**Results / Impact (Qualitative outcome)**
Equipment control can follow scheduled actions configured through the mobile interface, connecting the scheduling workflow to the control mechanism.

Search description: Scheduled equipment automation using a mobile interface, REST API and connected control mechanisms.

#### Sensor Data Analysis
2017–2018
Built a mobile tool that turns sensor readings into recommendations.

Technologies: Arduino, Android

Case-study route: `work/sensor-data-analysis/`

**Problem statement**
Raw sensor readings alone were not actionable in the intended mobile use case.

**Solution**
Developed a mobile tool using Arduino and Android that turns captured sensor readings into recommendations.

**Architecture**
1. Sensor readings (Measurements)
2. Arduino (Capture input)
3. Data interpretation (Derive recommendations)
4. Android app (Show results)

Flow: Measurements become recommendations; the diagram does not specify which device executes the interpretation logic.
Scope: Simplified logical view; sensor types, rules and connectivity are omitted.

**Results / Impact (Qualitative outcome)**
Captured sensor readings are converted into recommendations presented through the mobile tool, making the measurements usable in the intended workflow.

Search description: Arduino and Android sensor data analysis workflow that converts captured measurements into mobile recommendations.
Logo references: arduino, android

#### Attendance Automation
2016–2017
Automated attendance logging with connected devices and a mobile app.

Technologies: IoT, Android

Case-study route: `work/attendance-automation/`

**Problem statement**
Manual attendance recording required repetitive logging and made attendance information harder to manage.

**Solution**
Built connected-device and Android functionality to automate attendance capture and recording.

**Architecture**
1. Connected device (Attendance input)
2. Attendance processing (Record event)
3. Attendance log (Captured events)
4. Android app (Access attendance workflow)

Flow: Connected-device input is represented as an attendance event available through the mobile workflow; exact read/write direction is not asserted.
Scope: Simplified logical view; capture method, communication and storage details are omitted.

**Results / Impact (Qualitative outcome)**
Connected-device and mobile functionality automates attendance recording, providing captured attendance events without relying exclusively on manual logging.

Search description: Connected-device and Android attendance automation that captures attendance events digitally rather than relying on manual logging.
Logo references: android

### Personal Projects

#### AI Workflow & Project Operations Hub
Dec 2026–Present
Built a local-first project dashboard using JavaScript, browser storage and a local SQLite service. Track task ownership, review decisions and checkpoints; test with fictional data.

Technologies: JavaScript, Local Storage

Case-study route: `work/ai-assisted-project-operations-dashboard/`

**Problem statement**
Managing several AI-assisted workstreams made it difficult to see what was blocked, who owned the next step, and what changed since the previous review.

**Solution**
Built an offline dashboard for task ownership, review decisions, and checkpoint history. A browser preview uses local storage; a separate local Python service persists revision snapshots in SQLite, validates inputs and rejects stale writes. JSON import and export support manual review continuity.

**Architecture**
1. Owner / reviewer (Record decisions and ownership)
2. JavaScript dashboard (Attention queue, projects and checkpoints)
3. Browser storage (Offline preview); Local Python API (Validate and reject stale saves)
4. JSON import/export (Manual transfer); SQLite (Append revision history)

Flow: The local-storage preview and local API are alternative storage modes. The dashboard can import/export JSON; the API writes revision snapshots to SQLite. No automatic approval or live provider ingestion.
Scope: Personal local prototype with synthetic demonstration data; no hosted service, active provider ingestion or automated approval claim.

**Results / Impact (Demonstrated capability)**
The local dashboard makes blocked tasks, owners, approvals and checkpoint history visible together. JSON import/export and SQLite revision snapshots let reviews resume with a traceable record of changes; stale updates are rejected by the local service.

Search description: AI Workflow & Project Operations Hub: local-first project ownership, review decisions, SQLite history and synthetic-data prototype.
Logo references: javascript, python, sqlite

#### AI Development Automation
Dec 2026–Present
Designed scheduled and on-demand engineering workflows that inspect project state, avoid overlapping work, test scoped changes and route release decisions to the owner.

Technologies: AI-assisted Engineering, Automation

Case-study route: `work/schedule-automation/`

**Problem statement**
Long-running engineering projects can stall between sessions, duplicate work, or introduce changes before they are tested.

**Solution**
Established scheduled AI-assisted development and review runs that inspect repository state, avoid conflicting active work and choose the highest-priority unblocked task. Scoped changes are tested and documented before independent review or an owner decision.

**Architecture**
1. Scheduled trigger (Review or development cadence)
2. Preflight (Inspect current work and conflicts)
3. GitHub backlog (Choose permitted next task)
4. Scoped change (Isolated AI-assisted work)
5. Quality gates (Functional and performance checks)
6. Review / checkpoint (Record decision and evidence)

Flow: An occupied or blocked lane defers. A failed check returns to correction; review outcomes inform the next scheduled run.
Scope: Personal engineering workflow used for the owner’s projects. Cadence and configuration are omitted; successful releases are not automatic.

**Results / Impact (Demonstrated capability)**
Scheduled development and review runs sustain work between sessions while avoiding overlapping active tasks. Changes are tested and documented before independent review; failed checks return to correction rather than being released automatically.

Search description: Personal AI development automation for scoped repository work, non-overlapping assignments, independent tests and approval checkpoints.
Logo references: github

#### Hachenverse — Action RPG
Dec 2026–Present
An original eco-futurist, top-down single-player RPG prototype in Godot. Playable exploration, weapon-specific combat, equipment, companions, optional quests and versioned saves.

Technologies: Godot, Game Development

Case-study route: `work/game-prototyping/`

**Problem statement**
A flexible real-time RPG needs gameplay, world presentation and save compatibility to evolve together without sacrificing playability or responsiveness.

**Solution**
Built a playable top-down single-player prototype in Godot, with exploration, weapon-specific combat, enemy reactions, flexible equipment and optional quests. Modular gameplay state, versioned saves and regression and performance checks help protect progress through updates.

**Architecture**
1. Player input (Movement, targeting, controls)
2. Godot world (Terrain, encounters and interaction)
3. Combat & progression (Skills, equipment, quests)
4. Presentation (Animation, effects and HUD); Character state (Inventory, progress, quests)
5. Versioned save (Local persistence and migration)

Flow: World interactions update gameplay state and presentation. Character state loads and saves local progress; changes are tested in isolated builds.
Scope: Personal playable developer preview, not a finished game; multiplayer and native GPU performance are not verified.

**Results / Impact (Demonstrated capability)**
The development build supports playable exploration, real-time combat, equipment choices and optional quests. Versioned saves and regression checks support incremental updates without treating unverified performance or platform readiness as a release result.

Search description: Hachenverse original eco-futurist single-player action RPG prototype in Godot, with playable exploration, combat, gear and versioned saves.
Logo references: godot

#### Vitala — Personal Health OS
Dec 2026–Present
A local-first health information prototype with a dashboard for upcoming screenings and next-dose dates, built and tested using synthetic records only.

Technologies: Rust, Data Modelling

Case-study route: `work/health-record-dashboard/`

**Problem statement**
Screening dates and vaccination reminders are difficult to track when the supporting schedules and completed records are separate.

**Solution**
Implemented a private local overview that derives screening due dates from owner-configured intervals and saved completion records, including linked history and laboratory records. The overview combines due dates with recorded next-dose dates and recalculates when records change.

**Architecture**
1. Owner-entered records (Schedules, completion and dose dates)
2. Form validation (Validate inputs and links)
3. PostgreSQL (Schedules and record history)
4. Rust calculation (Derive next due dates); Recorded next doses (Read recorded dates)
5. Overview dashboard (Overdue and upcoming items)

Flow: The calculation reads stored schedule and history; recorded next-dose dates feed the overview independently.
Scope: Personal local prototype using synthetic health records only. No real health information, diagnosis, medical recommendations or hosted service claim.

**Results / Impact (Demonstrated capability)**
Screening due dates and recorded next-dose dates appear together and recalculate from saved history as records change. The overview makes it easier to identify upcoming reminders without searching each underlying record.

Search description: Vitala personal health information prototype with synthetic screening and next-dose reminder records, local data modelling and dashboard.
Logo references: postgresql, rust

#### Horizon — Personal Travel OS
Dec 2026–Present
A private, local-first travel planning and journaling prototype. GPX import detects duplicate tracks and selective export protects unrelated journal entries.

Technologies: Rust, GPX

Case-study route: `work/travel-track-import-export/`

**Problem statement**
Repeat GPS uploads can duplicate a journal, while exporting the whole journal risks sharing more location information than intended.

**Solution**
Built GPX import and selective route export in a private local application. Import validates coordinates and timestamps, hashes content to detect duplicates, and applies privacy-zone rules before saving observations. Export rechecks access and redacts restricted points from a selected route.

**Architecture**
1. GPX upload (Track segments and timestamps)
2. Rust parser (Validate coordinates and times)
3. Content hash (Detect repeat uploads)
4. Privacy filter (Suppress restricted locations)
5. PostgreSQL spatial data (Store observations and route gaps)
6. Single-track export (Recheck access and redact GPX)

Flow: Duplicate uploads return the existing result without storing another track. Export reads only the selected track and applies export privacy rules.
Scope: Personal local prototype; illustrative route processing with no real destinations, travel history, account details or hosted-service claim.

**Results / Impact (Demonstrated capability)**
Repeat GPX imports are detected without creating another stored track. Selected-route export with access and privacy checks avoids requiring the owner to share the entire journal.

Search description: Horizon personal travel OS prototype with local GPX import, duplicate detection and selected-route export without exposing travel history.
Logo references: rust, postgresql

#### My Schedule — Personal Timebox
Dec 2026–Present
A local browser planner built from reusable daily templates, with calendar reminders and a data-driven timeline. Public examples omit real schedules and account identifiers.

Technologies: JavaScript, Calendar Automation

Case-study route: `work/my-schedule/`

**Problem statement**
Maintaining a consistent daily routine across computers can create duplicated calendars and repetitive edits to a day’s plan.

**Solution**
Built a data-driven, local browser schedule with reusable weekday templates and individual day views. A shared rendering layer keeps display logic separate from schedule data, while calendar reminders support the planning workflow.

**Architecture**
1. Routine template (Reusable time-block structure)
2. Daily planner (Create a specific day view)
3. JavaScript rendering (Browser-based timeline)
4. Calendar reminders (Complement the schedule)

Flow: A reusable template produces daily planning views; the browser presents the selected day. Calendar reminders complement the planner.
Scope: Personal productivity project with generic example schedule information; account identities, live calendar identifiers, actual routines, reminder times and access configuration are not published.

**Results / Impact (Demonstrated capability)**
Separating reusable schedule data from the day view simplifies routine changes and avoids rebuilding the rendering logic for each day. The calendar supplies reminders without exposing the owner’s actual schedule in this public case study.

Search description: My Schedule local personal timebox planner with reusable daily templates, browser timeline and calendar reminders; privacy-safe reference.
Logo references: javascript

## AI Delivery Workflow
- 01 · InputHuman directionGoals, scope & constraints
- 02 · CoordinateAI orchestratorPrioritize, plan & assign
- Research & designRequirements, architecture
- ImplementationIsolated branches, code
- Review & testingEdge cases, evidence
- 04 · ShareGitHub handoffsPRs, checkpoints, evidence
- 05 · ValidateIndependent QAFunctional, security & performance gates
- 06 · ReleaseHuman approvalMerge, deploy & verify

↺ Failed gates return to correction; verified results inform the next backlog.
Scheduled and on-demand AI workflows use a shared repository for context, evidence and checkpoints. I set priorities and approval boundaries; independent checks guard quality before release.

## GitHub Activity

Display: rolling 90-day selected personal-project default-branch commits (including AI-assisted work), active days and daily heatmap. Aggregate data only; private names and code excluded.

## Skills and tools

### Data Engineering
- ETL / ELT Pipeline Design
- PySpark
- Micro-batch Processing
- Pipeline Unit Testing
- Data Modelling
- Data Warehousing
- Medallion Architecture
- Apache Airflow

### Microsoft Fabric & Azure
- Microsoft Fabric (Notebooks, Pipelines, DWH, Lakehouse, SQL DB, Dataflow Gen2)
- Azure Data Factory
- Azure Synapse
- Azure Data Lake Storage
- Azure SQL Database
- Azure Logic Apps
- Event Grid

### Databricks & Analytics
- Databricks (Workflows, Delta Lake, Unity Catalog)
- Power BI
- Alation Data Catalog
- Data Quality Frameworks
- Data Observability

### AI Engineering & Agent Orchestration
- AI-assisted Engineering
- Multi-Agent Orchestration
- AI Workflow Design
- Agent Delegation & Task Ownership
- Prompt & Context Design
- Scheduled Agent Workflows
- GitHub-based Agent Handoffs
- Independent QA & Quality Gates
- Performance Benchmarking & Regression Testing
- Human Approval & Merge Gates
- Checkpointing & Local Evidence
- Resource-Aware Agent Scheduling
- NLP / Text Classification
- Generative AI Integration

### AI Tools & Automation
- Codex
- Claude (including Cowork)
- ChatGPT
- Dot
- Duet
- Copilot
- n8n
- Zapier
- Power Automate
- Calendar Automation

### Cloud & DevOps
- Azure
- AWS (EKS, CloudWatch, SDK)
- GCP
- Terraform (IaC)
- CI/CD (GitHub, Azure DevOps)
- Docker / Kubernetes

### Languages & Frameworks
- Python
- SQL
- JavaScript / Node.js
- Bash / Shell
- PowerShell
- REST API Design

### API Integrations
- Salesforce
- HubSpot
- SharePoint
- Xero
- WorkGuru
- Zoho CRM
- ShiftCare
- Splose
- Employment Hero
- Gensolve
- Profisee
- FluentCRM
- ConnectSecure
- Halo
- SentinelOne
- NCentral

### Integration reference (anonymized)
WorkGuru, Zoho CRM, Employment Hero and Xero are supported by prior integration work notes; do not identify the client in public presentation. Do not assert completion or specific production topology beyond verified evidence.

## Certifications

### Microsoft
- Fabric Data Engineer Associate (DP-700) | Issued Nov 2025 | Issuer/product mark: fabric
- Azure AI Engineer Associate (AI-102) | Issued Nov 2024 | Issuer/product mark: azure
- Security, Compliance, and Identity Fundamentals (SC-900) | Issued Oct 2024 | Issuer/product mark: azure
- Fabric Analytics Engineer Associate (DP-600) | Issued Jul 2024 | Issuer/product mark: fabric
- Power BI Data Analyst Associate (PL-300) | Issued Jul 2024 | Issuer/product mark: azure
- Azure Data Engineer Associate (DP-203) | Issued Jul 2024 | Issuer/product mark: azure
- Power Platform Fundamentals (PL-900) | Issued Mar 2021 | Issuer/product mark: azure
- Azure AI Fundamentals (AI-900) | Issued Oct 2020 | Issuer/product mark: azure
- Azure Data Fundamentals (DP-900) | Issued Oct 2020 | Issuer/product mark: azure
- Azure Fundamentals (AZ-900) | Issued Apr 2020 | Issuer/product mark: azure

### Databricks
- Certified Generative AI Engineer Associate | Issued Oct 2025 | Issuer/product mark: databricks
- Certified Data Engineer Professional | Issued Jun 2024 | Issuer/product mark: databricks
- Certified Data Engineer Associate | Issued Jun 2024 | Issuer/product mark: databricks
- Certified Associate Developer | Issued Jun 2024 | Issuer/product mark: databricks
- Azure Platform Architect | Issued Jun 2024 | Issuer/product mark: databricks
- AWS Platform Architect | Issued Jun 2024 | Issuer/product mark: databricks
- GCP Platform Architect | Issued Jun 2024 | Issuer/product mark: databricks
- Generative AI Fundamentals | Issued Sep 2023 | Issuer/product mark: databricks
- Lakehouse Platform Fundamentals | Issued Sep 2023 | Issuer/product mark: databricks
- Platform Administrator | Issued Sep 2023 | Issuer/product mark: databricks
- SQL Analyst Associate | Issued Apr 2022 | Issuer/product mark: databricks

### Others
- Certified SAFe® Agilist — SAFe by Scaled Agile, Inc. | Issued Aug 2026 · Expires Aug 2027 | Issuer/product mark: safe
- Site Reliability Engineering Foundation — DevOps Institute | Issued Mar 2022 | Issuer/product mark: devops
- DevOps Foundations Certification — DevOps Institute | Issued Mar 2022 | Issuer/product mark: devops
- Professional Scrum Master 1 (PSM1) — Scrum.org | Issued Jul 2021 | Issuer/product mark: scrum
- Terraform Associate (HCTA0-002) — HashiCorp | Issued Aug 2020 | Issuer/product mark: terraform
- AWS Certified Cloud Practitioner (CLF-C01) | Issued Jan 2020 | Issuer/product mark: aws

## Education
- National University — Asia Pacific College (NU-APC)
- Bachelor of Science, Computer Science
- 2016 – 2019
- Cum Laude · 3.41 GPA · Best Project Award

## Public contact information

Feel free to reach out — whether it's about a project, a question, or just to connect.
- jayemfonacier@gmail.com (mailto:jayemfonacier@gmail.com)
- linkedin.com/in/jayemfonacier (https://linkedin.com/in/jayemfonacier)

## Architecture Lab
- Educational reference designs for Databricks, Microsoft Fabric and Snowflake. See [LAB_CONTENT.md](LAB_CONTENT.md) and lab-data.json for the complete design inventory.
- Interactive resource estimates model compute and storage units, not measured client consumption or monetary charges.

## Presentation rules
- Work Log: separate Professional Work and Personal Projects views with six entries per page; professional work is default. Personal product names are acknowledged, private repository details are not. Every entry has a unique case study with Problem, Solution, Architecture and Results / Impact.
- Skills and credentials: three representative entries per group, expand to read every remaining entry.
- Use verified brand assets for confirmed technologies and credential providers; use neutral symbols for unverified/generic components. Preserve sources in ICON_CREDITS.md and icon JSON files.
- Keep the hero and background concise; prioritize actual current data engineering, AI orchestration and delivery experience.
- No private client association or unverified metrics. Preserve verified dates and issue/expiry details.

## Website privacy and analytics
- Optional Google Analytics 4 Standard, disabled by default unless visitors consent.
- No advertising personalization, optional account sharing, or enhanced measurement.
- Private reports, canonical page paths and sanitized referrals.
- One compact Privacy & analytics control; visitor preferences and privacy notice: /privacy/.
