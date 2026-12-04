# Project State — Customer Support AI Agent

## AWS Environment
- Region: us-east-1
- Account: 592362302766
- Environment: Udacity VocLabs
- Runtime role: arn:aws:iam::592362302766:role/AmazonBedrockAgentCoreSDKRuntime-us-east-1-aa96c3a063
- Runtime role inline policy: BedrockAgentCoreRuntimeExecutionPolicy-customer_support_agent
- Browser permissions added and verified: StartBrowserSession, ConnectBrowserAutomationStream, StopBrowserSession
- Browser resource: arn:aws:bedrock-agentcore:us-east-1:aws:browser/aws.browser.v1

## Deployed Resources
- Runtime: customer_support_agent-x0977rERZO
- Runtime ARN: arn:aws:bedrock-agentcore:us-east-1:592362302766:runtime/customer_support_agent-x0977rERZO
- Endpoint: DEFAULT, READY
- S3 artifact: s3://apollo-cs-agent-kb-2026/customer_support_agent/deployment.zip
- CloudWatch log group: /aws/bedrock-agentcore/runtimes/customer_support_agent-x0977rERZO-DEFAULT

## Existing Integrations
- Gateway: CustomerSupportGateway (customersupportgateway-1upnphetsw), authorizer NONE
- Memory: customer_support_agent_mem-SG3BfhCcq4
- Lambda functions: order-tracker, refund-processor
- S3 bucket: apollo-cs-agent-kb-2026
- Knowledge Base: not created

## Verified
- Starter implementation and local integration tests completed.
- Gateway deployed read-only order lookup verified.
- Memory deployed cross-session retrieval verified.
- Loyalty deployed calculation tool invocation verified.
- Refund status and return-label tools tested locally with synthetic data.
- Refund initiation deliberately not invoked.
- Browser integration tested locally; deployed runtime previously denied StartBrowserSession.
- Browser IAM permissions added to runtime role and read-back verified.
- AgentCore Runtime deployed successfully and reports READY.
- Live deployed Nova Lite invocation returned a successful response.

## Outstanding
- Verify deployed runtime Browser access after IAM policy update.
- Verify deployed Code Interpreter access and refund read-only tools.
- Investigate X-Ray trace delivery warning.
- Knowledge Base architecture decision and policy test.
- CloudWatch observability evidence and GitHub backup.
- Cleanup plan review.

## Immediate Next Step
Invoke the deployed runtime browser tool against https://example.com and inspect its result and CloudWatch logs.

## Refund Safety Remediation — Historical Audit
- AWS Region: us-east-1
- Original audit identified unsafe refund behavior in the deployed Lambda.
- The local simulation-only replacement was subsequently tested and deployed.
- This historical section is superseded by the Refund Processor Safety Deployment section below.

## Refund Processor Safety Deployment — 2026-11-29

- AWS Region: us-east-1
- AWS Account: 592362302766
- Updated Lambda: refund-processor
- Lambda ARN: arn:aws:lambda:us-east-1:592362302766:function:refund-processor
- Handler: lambda_function.lambda_handler
- Runtime: python3.12
- State: Active
- LastUpdateStatus: Successful
- Deployed CodeSha256: gAfRWrI2nlz4OvXsx7oIWBhopvWVr7pIzFn5Q+Wepsc=
- Original deployment backup: /tmp/lambda-audit/refund/deployed.zip
- Local deployment package: /tmp/lambda-audit/refund/refund-processor.zip
- Refund processor behavior: simulation only; no financial transaction is executed.
- Refund initiation status: SIMULATED_NOT_PROCESSED
- Refund status lookup: NOT_TRACKED
- Return label lookup: NOT_GENERATED
- Automated refund tests: 11/11 passed
- Agent system prompt updated with simulation-only refund safeguards.
- No Gateway integration test has yet been performed against the updated Lambda.

Immediate next step:
- Verify initiate_refund, check_refund_status, and get_return_label through the existing AgentCore Gateway.

## Gateway Integration Verification — In Progress
- AWS Region: us-east-1
- Deployed resources unchanged.
- Refund processor deployment and local tests verified.
- Current phase: inspect existing MCP client and Gateway test mechanisms.
- Immediate next step: execute safe integration tests for all three refund tools through the existing Gateway.

## Refund Gateway Integration — Verified

- AWS Region: us-east-1
- Runtime: customer_support_agent-x0977rERZO
- Gateway: CustomerSupportGateway
- Lambda: refund-processor
- Synthetic order: ORD-TEST9002
- Synthetic refund ID: SIM-REF-975AC1F5
- Gateway tool discovery: all 6 tools available.
- initiate_refund: SIMULATED_NOT_PROCESSED — verified through Gateway.
- check_refund_status: NOT_TRACKED — verified through Gateway.
- get_return_label: NOT_GENERATED — verified through Gateway.
- Return label URL: null; no shipping provider connected.
- Financial transactions: none.
- Gateway integration assertions: 5/5 passed.
- Refund Lambda unit tests: 11/11 passed.
- MCP response envelope inspected and parsing behavior established.

Immediate next step:
- Begin deployed-agent end-to-end validation, including runtime tool integrations and rubric-required agentcore invoke evidence.

## Local Regression Verification — 2026-11-30

- AWS Region: us-east-1
- Runtime: customer_support_agent-x0977rERZO
- Python syntax compilation: passed for main.py, refund_processor.py, and refund tests.
- Refund Lambda unit tests: 11/11 passed.
- Gateway refund integration: all three operations verified.
- No AWS resources modified in this verification.
- Immediate next step: audit AgentCore deployment metadata before deployed-agent validation.

## AgentCore Memory Configuration Audit — 2026-11-30

- AWS Region: us-east-1
- Runtime: customer_support_agent-x0977rERZO — READY
- Memory ID: customer_support_agent_mem-SG3BfhCcq4
- Memory ARN: arn:aws:bedrock-agentcore:us-east-1:592362302766:memory/customer_support_agent_mem-SG3BfhCcq4
- Memory status: ACTIVE
- Active strategies: SemanticFacts, SessionSummaries, UserPreferences
- Event expiry: 30 days
- Application MemoryClient and MemoryHook use the existing Memory ID.
- Toolkit YAML NO_MEMORY setting is not evidence that application-level memory is disabled.
- No memory resources modified.
- Immediate next step: inspect AgentCore CLI invocation syntax before deployed-agent testing.

## Deployed Agent Smoke Test — 2026-11-30

- AWS Region: us-east-1
- Runtime: customer_support_agent-x0977rERZO
- Runtime ARN: arn:aws:bedrock-agentcore:us-east-1:592362302766:runtime/customer_support_agent-x0977rERZO
- Runtime status: READY
- Invocation method: boto3 bedrock-agentcore invoke_agent_runtime
- Session ID: deployed-smoke-test-20261130-0001
- Result: HTTP 200, application/json, non-empty coherent customer-support response.
- Local AgentCore CLI project discovery remains unresolved; direct AWS SDK invocation works.
- No AWS resources modified during this test.
- Immediate next step: inspect CloudWatch runtime logs for the successful invocation and errors.

## Deployed Agent Smoke Test — 2026-11-30

- AWS Region: us-east-1
- Runtime: customer_support_agent-x0977rERZO
- Runtime ARN: arn:aws:bedrock-agentcore:us-east-1:592362302766:runtime/customer_support_agent-x0977rERZO
- Runtime status: READY
- Invocation method: boto3 bedrock-agentcore invoke_agent_runtime
- Session ID: deployed-smoke-test-20261130-0001
- Result: HTTP 200, application/json, non-empty customer-support response.
- CloudWatch: invocation completed successfully in 2.815 seconds.
- Warning: urllib3 v2 reports AWS-LC FIPS/OpenSSL compatibility notice; investigation pending.
- Local AgentCore CLI project discovery remains unresolved; direct AWS SDK invocation works.
- No AWS resources modified during this test.
- Immediate next step: inspect dependency compatibility and continue deployed integration verification.

## CloudWatch Smoke Test Evidence — 2026-11-30

- AWS Region: us-east-1
- Runtime: customer_support_agent-x0977rERZO
- Session: deployed-smoke-test-20261130-0001
- CloudWatch request ID: 7f97ae0a-9b25-4739-8a1f-b8463232aecb
- Result: Invocation completed successfully in 2.815 seconds.
- Warning observed: urllib3 v2 OpenSSL compatibility notice with AWS-LC FIPS 5.9.0.
- No invocation errors appeared in the supplied log output.
- Immediate next step: inspect dependency versions and compatibility before any dependency change.

## Dependency Compatibility Audit — 2026-11-30

- AWS Region: us-east-1
- Runtime: customer_support_agent-x0977rERZO
- Runtime invocation: HTTP 200; CloudWatch successful execution in 2.815 seconds.
- Runtime warning: urllib3 2.8.0 reports AWS-LC FIPS/OpenSSL compatibility notice.
- Local Python 3.10.14 uses urllib3 1.26.6 and is not representative of the Python 3.13 runtime.
- No TLS or invocation failure demonstrated; dependency versions left unchanged.
- Immediate next step: inspect order-tracker test data before deployed Gateway order verification.

## Order Tracker Fixture Audit — 2026-11-30

- AWS Region: us-east-1
- Runtime: customer_support_agent-x0977rERZO — READY
- Order fixture inspected: ORD-001 belongs to CUST-123.
- Expected order data: SHIPPED, $89.99, UPS, TRK987654321.
- Existing order-tracker Lambda source was inspected; no resources modified.
- Immediate next step: verify order retrieval through the deployed AgentCore runtime and Gateway.

## Order Tracker Safe Logging Remediation — 2026-11-30

- AWS Region: us-east-1
- Runtime: customer_support_agent-x0977rERZO
- Lambda: order-tracker
- Removed full event logging and request parameter logging from lambda/order_tracker.py.
- Local syntax and functional tests passed for ORD-001.
- Verified logs do not contain customer ID, order ID, or authorization data.
- No AWS resources modified yet.
- Immediate next step: inspect deployed order-tracker Lambda configuration before code-only deployment.

## Order Tracker Deployment Backup — 2026-11-30

- AWS Region: us-east-1
- Lambda: order-tracker
- Original deployed package backed up to /tmp/order-tracker-deploy/backup/deployed-original.zip
- Original package SHA-256: c96c5f58c36cb01bbce79a79cf50d48548994ed420524cbf8564665dcb7ecfd6
- New package SHA-256: 9f30d144bfd296427c2f78946d0f195e8088a070e5e05749719c6fb8cd799e6b
- Both ZIP integrity checks passed.
- Immediate next step: deploy the safe-logging version while preserving existing Lambda configuration.

## Order Tracker Safe Logging Deployment — 2026-11-30

- AWS Region: us-east-1
- Lambda: order-tracker
- ARN: arn:aws:lambda:us-east-1:592362302766:function:order-tracker
- Deployment status: Successful; State Active
- Runtime/handler: python3.12 / lambda_function.lambda_handler
- Deployed CodeSha256: nzDRRL/SlkJ8L3iUbQ8ZXoCIoHDl4FdJcZxvuM15nms=
- Deployed package matches validated local ZIP.
- Original deployment backup retained at /tmp/order-tracker-deploy/backup/deployed-original.zip
- Immediate next step: invoke deployed Lambda and verify response and safe CloudWatch logging.

## Order Tracker Safe Logging — End-to-End Verification Complete

- AWS Region: us-east-1
- Lambda ARN: arn:aws:lambda:us-east-1:592362302766:function:order-tracker
- Deployed package SHA-256 (base64 CodeSha256): nzDRRL/SlkJ8L3iUbQ8ZXoCIoHDl4FdJcZxvuM15nms=
- Lambda state: Active
- LastUpdateStatus: Successful
- Runtime: python3.12
- Handler: lambda_function.lambda_handler
- Existing role, timeout (3 seconds), and memory (128 MB) preserved.
- Live invocation: HTTP 200; ORD-001 returned expected SHIPPED order data.
- CloudWatch: new invocation summary and route summary present.
- CloudWatch: no X-Amz-Security-Token, multiValueHeaders, or pathParameters in the isolated post-deployment log window.
- Historical pre-deployment log entries still exist; historical log retention review remains separate.
- Original deployment backup: /tmp/order-tracker-deploy/backup/deployed-original.zip
- Immediate next step: final repository diff, tests, and rubric review before committing.

## 2026-11-30 — Loyalty Calculation Correction
- Region: us-east-1
- Existing deployed resources unchanged: customer_support_agent-x0977rERZO, CustomerSupportGateway, customer_support_agent_mem-SG3BfhCcq4, order-tracker, refund-processor.
- Updated Code Interpreter and Decimal fallback Gold discount rules to apply 10% consistently.
- Updated Gold-standard regression test to expect $10 discount on a $100 order.
- Verification: 32/32 tests passed; main.py compilation passed; git diff --check passed.
- Not deployed: local main.py changes remain pending final review.
- Next: final source/configuration review before deployment.

## 2026-11-30 — Deployment Readiness
- Region: us-east-1; account: 592362302766.
- Existing AgentCore runtime: customer_support_agent-x0977rERZO.
- Existing Gateway: customersupportgateway-1upnphetsw.
- Existing Memory: customer_support_agent_mem-SG3BfhCcq4.
- Existing Lambda functions: order-tracker and refund-processor.
- Local verification: 32/32 tests passed; Python compilation passed; git diff --check passed.
- Removed generated test bytecode; verified __pycache__ ignore rule.
- Local source changes have NOT been deployed to AgentCore.
- Next: inspect AgentCore CLI deployment options and establish a non-destructive update path for the existing runtime.

## 2026-12-04 — Live Knowledge Base Retrieval Evidence
- Existing AgentCore runtime in us-east-1 returned HTTP 200 for a live knowledge-base return-policy query.
- Captured terminal evidence: starter/screenshots/14-live-knowledge-base-retrieval.png.
- Preserved prior knowledge-base evidence: screenshots/08a, 08b, and 08c.
- No AWS resources were created or modified during this evidence capture.
- Immediate next step: final repository, dependency, and GitHub consistency audit before submission.

## 2026-12-04 — Final Validation Passed
- Complete test suite: 59 passed, 6 subtests passed.
- Loyalty tests: 24 passed.
- Python syntax, uv lock check, and git diff check passed.
- One upstream Pydantic deprecation warning remains; no test failures.
- No AWS resources changed; existing AgentCore runtime remains version 5.
- Immediate next step: final repository, screenshot, and GitHub safety audit before staging.

## 2026-12-04 — Existing Runtime Update Attempt
- Preflight confirmed bedrock-agentcore-starter-toolkit 0.3.14.
- Existing deployment configuration uses direct_code_deploy and identifies runtime customer_support_agent-x0977rERZO.
- Existing runtime was READY at version 5 before deployment.
- GitHub backup commit: 5cc3a1502960a8e295988cdbd5d03c8e2e8a6597.
- Immediate next step: deploy latest validated source using the Python AgentCore toolkit, then verify runtime version and health.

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
