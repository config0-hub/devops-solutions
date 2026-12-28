# Step Functions state machine for CodeBuild

The workflow creates `<ci_environment>-<step_function_name>` and its IAM role.
The state machine calls the CI environment's Lambda functions to process a
webhook, upload the source to S3 and start CodeBuild. It polls `ci-shared-runs`
every 30 seconds and calls the status Lambda if the result is missing at the
deadline. The run page shows `arn` and `role_arn`.

## Variables

### Required

| Name | Description | Default |
|------|-------------|---------|
| step_function_name | Base name for the state machine, IAM role and policy | &nbsp; |
| ci_environment | Prefix for the state machine and Lambda function names | &nbsp; |

### Optional

| Name | Description | Default |
|------|-------------|---------|
| aws_default_region | Default AWS region | `us-east-1` |

## Dependencies

### Subworkflows
- [config0-hub:::config0_core::tf_executor](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/tf_executor)

### Execgroups
- [config0-hub:::devops-solutions::codebuild_ci_stepf](https://api-app.config0.com/web_api/v1.0/exec/groups/config0-hub/devops-solutions/codebuild_ci_stepf)

### Scripts

The execgroup calls `config0-hub:::terraform::resource_wrapper`.

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
</pre>
