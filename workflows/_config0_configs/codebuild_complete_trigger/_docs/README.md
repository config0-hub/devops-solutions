# Route CodeBuild completion events to Lambda

EventBridge sends matching CodeBuild events to an SNS topic. The topic
invokes the subscribed Lambda function. The workflow requests `sns_topic_arn`,
`cloudwatch_arn` and `endpoint` for the run page.

## Variables

### Required

| Name | Description | Default |
|------|------------|---------|
| topic_name | SNS topic name | &nbsp; |
| lambda_name | Lambda function name | &nbsp; |

### Optional

| Name | Description | Default |
|------|------------|---------|
| initiator | Match builds from this initiator and include `FAULT` and `TIMED_OUT` events. Without a filter, the rule excludes those two statuses. | `null` |
| aws_default_region | AWS region for the event rule and topic | `us-east-1` |

## Dependencies

### Subworkflows

- [config0-hub:::config0_core::tf_executor](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/stacks/config0-hub/tf_executor/default)

### Execgroups

- [config0-hub:::aws::codebuild_evntbrdg_sns_lambda](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/exec/groups/config0-hub/aws/codebuild_evntbrdg_sns_lambda/default)

### Scripts

- [config0-hub:::terraform::resource_wrapper](http://config0.http.redirects.s3-website-us-east-1.amazonaws.com/assets/scripts/config0-hub/terraform/resource_wrapper/default)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>
