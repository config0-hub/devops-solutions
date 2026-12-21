# Step Functions workflow for CodeBuild

This module creates a state machine, an execution role and an inline IAM policy.
The state machine processes a webhook, packages the source in S3 and starts a
CodeBuild build. Each of those Lambda tasks must return `continue: true` for
the workflow to proceed.

## Requirements

- OpenTofu or Terraform `>= 1.1.0` and `hashicorp/aws` `~> 5.0`
- The `ci-shared-runs` DynamoDB table and the four Lambda functions below in the same account and region

## Usage

```hcl
module "cicd_pipeline" {
  source             = "./modules/cicd-pipeline"
  ci_environment     = "dev"
  aws_default_region = "us-east-1"
  step_function_name = "my-cicd-pipeline"
}
```

The example names the state machine `dev-my-cicd-pipeline`. The module also
prefixes each Lambda name with `dev-`. The IAM role and policy use only
`step_function_name` with the suffixes `-role` and `-policy`.

## Inputs

| Name | Type | Purpose | Default |
|------|------|---------|---------|
| `ci_environment` | string | State machine and Lambda name prefix | Required |
| `aws_default_region` | string | AWS region | `eu-west-1` |
| `step_function_name` | string | State machine base name | `apigw-codebuild-ci` |
| `process_webhook` | string | Lambda that processes repository events | `process-webhook` |
| `pkgcode_to_s3` | string | Lambda that uploads source archives | `pkgcode-to-s3` |
| `trigger_codebuild` | string | Lambda that starts the build | `trigger-codebuild` |
| `check_codebuild` | string | Lambda that checks the build at its deadline | `check-codebuild` |
| `cloud_tags` | map(string) | Default tags for AWS resources that support tagging | `{}` |

## Build completion

`CheckCodebuild` reads `build_status` from `ci-shared-runs` every 30 seconds
using `run_id` as the row key. A value of `successful` ends the workflow.
Any other recorded status leads to `BuildFailed`. If no status has arrived by
`build_deadline`, `CheckAtDeadline` invokes the status Lambda with `build_id`.
Only a `successful` response passes that check.

## Outputs

- `arn` identifies the state machine.
- `role_arn` identifies its IAM execution role.

## License

Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
