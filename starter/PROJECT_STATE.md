# AI Support Agent — Project State

## AWS Environment
- Region: us-east-1
- AgentCore Runtime: customer_support_agent-x0977rERZO, version 2, Active
- Gateway: CustomerSupportGateway (customersupportgateway-1upnphetsw)
- Memory: customer_support_agent_mem-SG3BfhCcq4 (ACTIVE; three strategies)
- Lambda functions: order-tracker and refund-processor
- S3 bucket: apollo-cs-agent-kb-2026
- Deployment artifact: s3://apollo-cs-agent-kb-2026/customer_support_agent/deployment.zip

## Completed
- AgentCore Runtime deployed and live invocation previously successful.
- Gateway and Memory configured.
- Both Lambda functions deployed.
- Browser integration migrated to AgentCore BrowserClient and Playwright CDP.
- Live browser retrieval from https://example.com succeeded with HTTP 200.
- Browser URL validation and request interception tests passed.
- Browser sessions use unique per-request names and browser connections are closed.
- Loyalty calculations include tier discount percentage and remote output validation.
- Deterministic local loyalty fallback is implemented.
- Full local test suite: 59 passed, 6 subtests passed.
- Python syntax validation passed.
- uv lock validation passed.
- Git patch whitespace validation passed.

## Known Limitations
- Knowledge Base has NOT been created/configured; KB_ID remains empty.
- Code Interpreter remote execution is NOT verified because the lab IAM role denied access.
- Loyalty fallback is tested; successful remote Code Interpreter execution is not.
- Refund operation is simulation-only.
- Gateway authorizer is NONE.
- Agent operates in single-customer demonstration mode using server-controlled actor CUST-123.
- Caller-supplied session IDs are not authentication credentials.
- Browser DNS validation does not replace network-level egress restrictions.
- A Pydantic deprecation warning originates from the installed bedrock_agentcore dependency.

## Definition of Done Remaining
- Audit AWS IAM permissions and existing resources before creating a Knowledge Base.
- Create/configure the Knowledge Base from the existing S3 content, synchronize it, set KB_ID, and verify retrieval.
- Verify Gateway-backed API and Lambda tools with successful, well-formed outputs.
- Demonstrate Memory recall across separate sessions for the same demonstration customer.
- Verify Code Interpreter remote execution if lab permissions allow; otherwise document the IAM limitation and tested fallback.
- Run final acceptance tests and capture submission evidence.
- Review secrets and final Git diff.
- Commit and push the verified changes to the configured GitHub remote.
- Review AWS resource cleanup requirements and lab budget before deleting anything.

## Immediate Next Step
- Complete the final repository and secret review, then create a verified Git commit and push it to origin/master.

## Managed Knowledge Base S3 Connector — December 2, 2026
- AWS Region: us-east-1
- Account: 592362302766
- Knowledge Base: apollo-customer-support-kb
- Knowledge Base ID: FDYYOZPQQB (ACTIVE)
- S3 Data Source: apollo-customer-support-catalog
- Data Source ID: 3C4N0FUVSI (initial status CREATING)
- S3 Bucket: apollo-cs-agent-kb-2026
- Inclusion Prefix: product_catalog.txt
- Completed: Managed Knowledge Base and managed S3 connector created
- Pending: Verify data source AVAILABLE; resolve catalog return-policy conflict; ingest catalog
- Next: Verify connector status

## Catalog Policy Correction — December 2, 2026
- AWS Region: us-east-1
- Knowledge Base ID: FDYYOZPQQB (ACTIVE)
- Data Source ID: 3C4N0FUVSI (AVAILABLE)
- Catalog: starter/product_catalog.txt
- S3 Object: s3://apollo-cs-agent-kb-2026/product_catalog.txt
- Policy handling: General electronics return window remains 15 days.
- Conflicting product-specific 30-day claims are explicitly marked UNVERIFIED.
- Ingestion: Not yet started.
- Next: Verify S3 synchronization, then start ingestion.
