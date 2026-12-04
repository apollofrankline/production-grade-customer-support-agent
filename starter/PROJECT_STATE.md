# AI Support Agent — Project State

## AWS Environment
- Region: us-east-1
- AWS Account: 592362302766
- AgentCore Runtime: customer_support_agent-x0977rERZO
- Runtime ARN: arn:aws:bedrock-agentcore:us-east-1:592362302766:runtime/customer_support_agent-x0977rERZO
- Runtime Version: 4
- Runtime Status: READY
- Runtime Endpoint: DEFAULT (live version 4)
- Runtime Execution Role: AmazonBedrockAgentCoreSDKRuntime-us-east-1-aa96c3a063
- Gateway: CustomerSupportGateway (customersupportgateway-1upnphetsw)
- Memory: customer_support_agent_mem-SG3BfhCcq4
- Lambda functions: order-tracker and refund-processor
- S3 bucket: apollo-cs-agent-kb-2026
- Deployment artifact: s3://apollo-cs-agent-kb-2026/customer_support_agent/deployment.zip
- Deployment backup: s3://apollo-cs-agent-kb-2026/customer_support_agent/deployment.zip.pre-update-20261204

## Knowledge Base
- Name: apollo-customer-support-kb
- Knowledge Base ID: FDYYOZPQQB
- Status: ACTIVE
- Data source: apollo-customer-support-catalog
- Data source ID: 3C4N0FUVSI
- Data source status: AVAILABLE
- Source file: starter/product_catalog.txt
- S3 object: s3://apollo-cs-agent-kb-2026/product_catalog.txt
- Latest ingestion job: JSA3X25EF5
- Latest ingestion result: 1 scanned, 1 added, 0 failed
- Retrieval implementation: Bedrock Retrieve API with managedSearchConfiguration and five results
- Runtime IAM permission: bedrock:Retrieve scoped to the Knowledge Base ARN and verified
- Live retrieval acceptance: PASSED
- Confirmed general electronics return policy: 15 days from delivery
- Product-specific 30-day return claims: UNVERIFIED; agent correctly avoids promising them

## Completed Engineering Work
- AgentCore Runtime deployed and live invocation successful.
- Runtime updated to version 4.
- Gateway and Memory resources configured.
- Both Lambda functions deployed.
- Browser integration migrated to AgentCore BrowserClient and Playwright CDP.
- Live browser retrieval from https://example.com succeeded with HTTP 200.
- Browser URL validation and request interception tests passed.
- Browser sessions use unique per-request names and browser connections are closed.
- Loyalty calculations include tier discount percentage and remote output validation.
- Deterministic local loyalty fallback implemented.
- Previous full local test suite: 59 passed, 6 subtests passed.
- Python syntax validation passed.
- uv lock validation passed.
- Git patch whitespace validation passed.
- Managed Knowledge Base and S3 connector created and ingestion completed.
- Catalog return-policy conflict resolved: general electronics 15 days; product-specific 30-day claims marked UNVERIFIED.
- Application configured with the active Knowledge Base ID.
- Runtime IAM retrieval permission added and verified.
- Live deployed invocation returned the grounded 15-day policy and correctly identified unverified claims.

## Known Limitations
- Code Interpreter remote execution is not verified because the lab IAM role denied access.
- Loyalty fallback is tested; successful remote Code Interpreter execution is not.
- Refund operation is simulation-only.
- Gateway authorizer is NONE.
- Agent operates in single-customer demonstration mode using server-controlled actor CUST-123.
- Caller-supplied session IDs are not authentication credentials.
- Browser DNS validation does not replace network-level egress restrictions.
- A Pydantic deprecation warning originates from the installed bedrock_agentcore dependency.
- Gateway-backed API and Lambda tools still require final end-to-end acceptance evidence.
- Memory recall across separate sessions still requires final acceptance evidence.

## Definition of Done
- [x] Agent deployed to AgentCore runtime.
- [x] Knowledge Base created and active.
- [x] S3 data source available and ingestion completed without failures.
- [x] Application configured with the Knowledge Base ID.
- [x] Runtime IAM retrieval permission verified.
- [x] Live Knowledge Base retrieval returned the grounded 15-day policy.
- [x] Product-specific 30-day claims correctly treated as unverified.
- [x] Previous local test suite passed: 59 tests and 6 subtests.
- [x] Gateway-backed API and Lambda tool acceptance evidence (all six tools verified).
- [x] Memory persistence and recall across separate runtime sessions demonstrated (SEMANTIC and USER_PREFERENCE).
- [x] Code Interpreter IAM limitation documented; deterministic full-calculation fallback tested.
- [x] Final repository and manual secret-pattern review completed (gitleaks unavailable).
- [ ] Verified changes committed and pushed to GitHub.
- [ ] AWS resource cleanup and lab budget reviewed (pending final review).

## Immediate Next Step
Commit and push verified documentation, then review AWS cleanup and lab budget.

## GitHub Backup — December 4, 2026
- Repository: https://github.com/apollofrankline/production-grade-customer-support-agent
- Branch: master
- Commit: 802ad27c2381a8551b7fd55312d00fbf6bca9d32
- Commit message: Integrate managed Knowledge Base retrieval
- Local working tree at that checkpoint: Clean; later acceptance notes are recorded in subsequent sections.
- Remote synchronization: Verified with git ls-remote
- Gateway and Memory acceptance subsequently completed; Code Interpreter limitation documented. Next: final repository review and AWS cleanup/budget review.

## Gateway Acceptance — December 4, 2026

- Runtime: customer_support_agent-x0977rERZO, version 4, READY.
- Gateway: customersupportgateway-1upnphetsw, READY.
- Order tools verified through runtime and CloudWatch: get_customer, get_customer_orders, get_order.
- Refund tools verified through runtime and CloudWatch: initiate_refund (simulation only), check_refund_status (NOT_TRACKED), get_return_label (NOT_GENERATED).
- Refund processing and return-label generation are simulations; no real financial transaction or shipping integration exists.
- Memory cross-session recall subsequently verified; see AgentCore Memory Acceptance section.

## AgentCore Memory Acceptance — December 4, 2026

- Memory resource: customer_support_agent_mem-SG3BfhCcq4.
- Direct Memory API access verified; three strategies returned: SEMANTIC, SUMMARIZATION, USER_PREFERENCE.
- Runtime write invocation succeeded using actor CUST-123 and Memory session memory-write-20261204.
- Runtime recall invocation succeeded using the same actor and a different Memory session memory-read-20261204.
- Runtime session IDs were also distinct and explicitly supplied through agentcore invoke --session-id.
- Retrieved response correctly identified the numbered-list support preference.
- Direct Memory retrieval confirmed persisted SEMANTIC and USER_PREFERENCE records.
- An older bullet-point preference was also retained, confirming multiple preferences can coexist.
- Session-specific summary namespaces returned zero records; summarization acceptance remains unverified.
- Memory is integrated in application code even though toolkit configuration reports NO_MEMORY.
- Production caveat: actor identity is hardcoded to CUST-123; production must derive actor identity from verified authentication.
- Code Interpreter limitation and fallback subsequently documented; see Code Interpreter Acceptance section.


## Code Interpreter Acceptance — December 4, 2026

- Remote execution uses AgentCore Code Interpreter through code_session(REGION).
- The lab execution role explicitly denies StartCodeInterpreterSession; successful remote execution is not verified.
- The application catches execution failures and uses a deterministic local fallback.
- The fallback uses Decimal arithmetic and reproduces points redemption, tier discount, final total, savings, points earned, and remaining points.
- Fallback output explicitly sets fallback_mode=true; remote output must set fallback_mode=false.
- Remote output is validated for stream structure, exit codes, JSON fields, types, and independently recomputed expected values.
- The local fallback was previously tested; remote Code Interpreter execution remains an environmental limitation, not a completed remote integration.
- No IAM escalation or permission broadening will be attempted in the restricted lab.
- Next: commit and push verified documentation, then review AWS resource cleanup and budget.

## Latest Working State — December 4, 2026

- AWS Region: us-east-1
- AWS Account: 592362302766
- AgentCore Runtime: customer_support_agent-x0977rERZO
- Runtime ARN: arn:aws:bedrock-agentcore:us-east-1:592362302766:runtime/customer_support_agent-x0977rERZO
- Latest recorded deployed version: 5 (READY); default endpoint was recorded as version 5.
- Deployment method: direct_code_deploy.
- Browser implementation migrated to authenticated WebSocket CDP; Playwright dependency removed.
- Screenshots 09–13 captured for order tracking, refund, memory, and browser evidence.
- Previous local verification: 59 tests passed; Python syntax validation passed.
- Dependency cleanup: Playwright and its unused greenlet dependency removed from project and lockfile.
- Current uncommitted work includes browser test changes and loyalty execution-mode prompt clarification.
- The loyalty prompt clarification has passed Python syntax compilation but has not yet been verified on a newly deployed runtime.
- Remote Code Interpreter execution remains blocked by the lab IAM limitation; deterministic local fallback is available.
- Refund processing remains simulation-only.
- No new runtime deployment has been performed for the latest loyalty prompt change.
- Immediate next step: review the complete application and browser-test diffs, validate the lockfile, then decide whether the existing runtime should be updated.

## 2026-12-04 — Final Validation and Submission Readiness
- Complete test suite: 59 passed, 6 subtests passed; loyalty tests: 24 passed.
- Python syntax compilation, uv lock check, and git diff check passed.
- Six new execution screenshots added for order tracking, refund, memory, browser, and knowledge-base evidence.
- Browser implementation uses AgentCore BrowserClient and native WebSocket/CDP; Playwright dependency removed.
- At this earlier checkpoint, remote Code Interpreter was restricted by lab IAM; deterministic local fallback was retained. Refund processing is a simulation.
- At this earlier checkpoint, no new runtime deployment had been performed; the existing AgentCore runtime was version 5.
- Immediate next step: inspect staged changes, then commit and push the approved resubmission.

## 2026-12-04 — Runtime Version 6 and Live Loyalty Verification
- AWS Region: us-east-1; Account: 592362302766.
- Runtime: customer_support_agent-x0977rERZO, version 6, status READY.
- Default endpoint: version 6, status READY.
- Deployment artifact: s3://apollo-cs-agent-kb-2026/customer_support_agent/deployment.zip.
- Live invocation: HTTP 200 using session reviewer-loyalty-live-20261204-session-002.
- Loyalty test: Gold, 4,000 points, $100 standard order; verified $40 redemption, $6 tier discount, $54 final total, and 54 points earned.
- Execution mode: remote Code Interpreter confirmed by validated tool result fallback_mode=false.
- Completed: local test suite, deployment, runtime health verification, and live loyalty test.
- Immediate next step: inspect and commit the final project state documentation to GitHub.
