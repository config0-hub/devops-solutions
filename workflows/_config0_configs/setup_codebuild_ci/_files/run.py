"""
# Copyright (C) 2025 Gary Leong <gary@config0.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

import os


class Main(newSchedWorkflow):

    def __init__(self, workflowargs):
        newSchedWorkflow.__init__(self, workflowargs)

        # Add default variables
        self.parse.add_required(key="ci_environment",
                                types="str",
                                default="config0-eval")

        self.parse.add_optional(key="aws_default_region",
                                types="str",
                                default="us-east-1")

        # this is required to make the buckets unique
        self.parse.add_optional(key="suffix_id",
                                types="str")

        self.parse.add_optional(key="suffix_length",
                                types="int",
                                default="4")

        self.parse.add_optional(key="cloud_tags_hash",
                                types="str")

        self.parse.add_optional(key="bucket_acl",
                                types="str",
                                default="private")

        self.parse.add_optional(key="bucket_expire_days",
                                types="int",
                                default="7")

        self.parse.add_optional(key="runtime",
                                types="str",
                                default="python3.11")

        # Add subworkflow
        self.workflow.add_subworkflow("config0-hub:::aws_storage::aws_s3_bucket")
        self.workflow.add_subworkflow("config0-hub:::aws_storage::aws_dynamodb")
        self.workflow.add_subworkflow("config0-hub:::aws::aws-lambda-python-codebuild", "py_lambda")
        self.workflow.add_subworkflow("config0-hub:::aws_networking::apigw_lambda-integ", "apigw")
        self.workflow.add_subworkflow("config0-hub:::devops-solutions::codebuild_stepf_ci")
        self.workflow.add_subworkflow("config0-hub:::devops-solutions::codebuild_complete_trigger",
                                      "sns_subscription")

        # this is lock versioning of execgroups
        self.workflow.add_execgroup("config0-hub:::github::lambda_trigger_stepf")
        self.workflow.add_execgroup("config0-hub:::github::lambda_codebuild_ci")
        self.workflow.init_execgroups()
        self.workflow.init_subworkflows()

    def _setup_vars(self):

        self.workflow.init_variables()
        self.workflow.set_variable("lambda_layers", f"arn:aws:lambda:{self.workflow.aws_default_region}:553035198032:layer:git-lambda2:8")

    def _determine_suffix_id(self):
        if self.workflow.get_attr("suffix_id"):
            return str(self.workflow.suffix_id).lower()

        return self.workflow.serialize(self.workflow.ci_environment, json=False)[0:int(self.workflow.suffix_length)].lower()

    def _set_cloud_tag_hash(self):
        # cloud_tags_hash is optional: unset means no caller tags.
        if self.workflow.get_attr("cloud_tags_hash"):
            cloud_tags = self.workflow.deserialize(self.workflow.cloud_tags_hash, json=True)
        else:
            cloud_tags = {}

        cloud_tags.update({
            "ci_environment": self.workflow.ci_environment
        })

        return self.workflow.serialize(cloud_tags, json=False)

    def _get_env_vars_lambda_hashes(self):
        base_hash = self.workflow.serialize({"ENV": "build"}, json=False)

        # this setting is for processing the webhook
        env_vars = {
            "ENV": "build",
            "DEBUG_LAMBDA": "true",
            "BUILD_TTL": "60",
            "BUILD_RUNS": "ci-shared-runs",
            "BUILD_SETTINGS": "ci-shared-settings"
        }

        return base_hash, self.workflow.serialize(env_vars, json=False)

    def _s3(self, cloud_tags_hash):
        suffix_id = self._determine_suffix_id()

        if "_" in self.workflow.ci_environment:
            msg = "Cannot use underscores (Only hyphens) in the ci_environment"
            raise Exception(msg)

        # perm shared bucket
        s3_bucket = f"ci-shared-{self.workflow.ci_environment}-{suffix_id}"

        arguments = {
            "bucket": s3_bucket,
            "acl": self.workflow.bucket_acl,
            "cloud_tags_hash": cloud_tags_hash,
            "force_destroy": "true",
            "enable_lifecycle": "false",
            "aws_default_region": self.workflow.aws_default_region
        }

        human_description = f"Create s3 bucket {s3_bucket}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        self.workflow.aws_s3_bucket.insert(display=True,
                                           **inputargs)

        # temp shared bucket
        s3_bucket = f"ci-shared-{self.workflow.ci_environment}-{suffix_id}-tmp"

        arguments = {
            "bucket": s3_bucket,
            "acl": self.workflow.bucket_acl,
            "cloud_tags_hash": cloud_tags_hash,
            "expire_days": self.workflow.bucket_expire_days,
            "force_destroy": "true",
            "enable_lifecycle": "true",
            "aws_default_region": self.workflow.aws_default_region
        }

        human_description = f"Create s3 bucket {s3_bucket}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        self.workflow.aws_s3_bucket.insert(display=True,
                                       **inputargs)

    def _dynamodb(self, cloud_tags_hash):
        dynamodb_names = [
            "ci-shared-runs",
            "ci-shared-settings"
        ]

        for dynamodb_name in dynamodb_names:
            arguments = {
                "dynamodb_name": dynamodb_name,
                "cloud_tags_hash": cloud_tags_hash,
                "aws_default_region": self.workflow.aws_default_region
            }

            human_description = f"Create dynamodb {dynamodb_name}"
            inputargs = {
                "arguments": arguments,
                "automation_phase": "infrastructure",
                "human_description": human_description
            }

            self.workflow.aws_dynamodb.insert(display=True, **inputargs)

    def _get_log_policy(self):
        _statement = {
            "Action": [
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ],
            "Resource": ("arn:aws:logs:${aws_default_region}:${aws_account_id}:log-group:"
                         f"/aws/lambda/{self.workflow.ci_environment}-*:*"),
            "Effect": "Allow"
        }

        return _statement

    def _get_dynamodb_policy(self):
        dynamodb_name_runs = "ci-shared-runs"
        dynamodb_name_settings = "ci-shared-settings"
        arn_dynamodb_name_runs = f"arn:aws:dynamodb:{self.workflow.aws_default_region}:" + '${aws_account_id}:table/' + dynamodb_name_runs
        arn_dynamodb_name_settings = f"arn:aws:dynamodb:{self.workflow.aws_default_region}:" + '${aws_account_id}:table/' + dynamodb_name_settings

        _statement = {
            "Effect": "Allow",
            "Action": [
                "dynamodb:DescribeTable",
                "dynamodb:PartiQLInsert",
                "dynamodb:GetItem",
                "dynamodb:BatchGetItem",
                "dynamodb:BatchWriteItem",
                "dynamodb:UpdateTimeToLive",
                "dynamodb:PutItem",
                "dynamodb:PartiQLUpdate",
                "dynamodb:Scan",
                "dynamodb:UpdateItem",
                "dynamodb:UpdateTable",
                "dynamodb:GetRecords",
                "dynamodb:ListTables",
                "dynamodb:DeleteItem",
                "dynamodb:ListTagsOfResource",
                "dynamodb:PartiQLSelect",
                "dynamodb:ConditionCheckItem",
                "dynamodb:Query",
                "dynamodb:DescribeTimeToLive",
                "dynamodb:ListStreams",
                "dynamodb:PartiQLDelete"
            ],
            "Resource": [arn_dynamodb_name_runs,
                        arn_dynamodb_name_settings]
        }

        return _statement

    def _get_s3_policies(self):
        statements = []
        s3_bucket = self._get_s3_bucket()

        arn_s3_bucket = f"arn:aws:s3:::{s3_bucket}"
        arn_s3_bucket_tmp = f"arn:aws:s3:::{s3_bucket}-tmp"

        _statement = {
            "Effect": "Allow",
            "Action": [
                "s3:ListBucket",
                "s3:GetObject",
                "s3:PutObject",
                "s3:DeleteObject"
            ],
            "Resource": [arn_s3_bucket,
                        arn_s3_bucket_tmp,
                        f"{arn_s3_bucket}/*",
                        f"{arn_s3_bucket_tmp}/*"]
        }

        statements.append(_statement)

        _statement = {
            "Effect": "Allow",
            "Action": [
                "s3:ListAllMyBuckets",
                "ssm:*"
            ],
            "Resource": "*"
        }

        statements.append(_statement)

        return statements

    def _get_lambda_policy(self):
        _action = ["lambda:TagResource",
                  "lambda:GetFunctionConfiguration",
                  "lambda:ListProvisionedConcurrencyConfigs",
                  "lambda:GetProvisionedConcurrencyConfig",
                  "lambda:ListLayerVersions",
                  "lambda:ListLayers",
                  "lambda:ListCodeSigningConfigs",
                  "lambda:GetAlias",
                  "lambda:ListFunctions",
                  "lambda:GetEventSourceMapping",
                  "lambda:InvokeFunction",
                  "lambda:ListAliases",
                  "lambda:GetFunctionCodeSigningConfig",
                  "lambda:ListFunctionEventInvokeConfigs",
                  "lambda:ListFunctionsByCodeSigningConfig",
                  "lambda:GetFunctionConcurrency",
                  "lambda:ListEventSourceMappings",
                  "lambda:ListVersionsByFunction",
                  "lambda:GetLayerVersion",
                  "lambda:InvokeAsync",
                  "lambda:GetAccountSettings",
                  "lambda:GetLayerVersionPolicy",
                  "lambda:UntagResource",
                  "lambda:ListTags",
                  "lambda:GetFunction",
                  "lambda:GetFunctionEventInvokeConfig",
                  "lambda:GetCodeSigningConfig",
                  "lambda:GetPolicy"]

        _statement = {"Action": _action,
                     "Resource": "*",
                     "Effect": "Allow"}

        return _statement

    def _get_codebuild_policy(self):
        _action = ["codebuild:ListReportsForReportGroup",
                  "codebuild:ListBuildsForProject",
                  "codebuild:BatchGetBuilds",
                  "codebuild:StopBuildBatch",
                  "codebuild:ListReports",
                  "codebuild:DeleteBuildBatch",
                  "codebuild:BatchGetReports",
                  "codebuild:ListCuratedEnvironmentImages",
                  "codebuild:ListBuildBatches",
                  "codebuild:ListBuilds",
                  "codebuild:BatchDeleteBuilds",
                  "codebuild:StartBuild",
                  "codebuild:BatchGetBuildBatches",
                  "codebuild:GetResourcePolicy",
                  "codebuild:StopBuild",
                  "codebuild:RetryBuild",
                  "codebuild:ImportSourceCredentials",
                  "codebuild:BatchGetReportGroups",
                  "codebuild:BatchGetProjects",
                  "codebuild:RetryBuildBatch",
                  "codebuild:StartBuildBatch"]

        _statement = {"Action": _action,
                     "Resource": "*",
                     "Effect": "Allow"}

        return _statement

    def _get_stepf_policy(self):
        _action = [
            "states:StartExecution",
            "states:StopExecution",
            "states:DescribeExecution",
            "states:ListExecutions",
            "states:DescribeStateMachine",
            "states:GetExecutionHistory"
        ]

        _statement = {"Action": _action,
                     "Resource": "*",
                     "Effect": "Allow"}

        return _statement

    def _get_policy_template_hash(self):
        statements = []

        _statement = {"Action": ["ssm:*"],
                     "Resource": "*",
                     "Effect": "Allow"}

        statements.append(_statement)
        statements.append(self._get_log_policy())
        statements.append(self._get_dynamodb_policy())
        statements.extend(self._get_s3_policies())
        statements.append(self._get_lambda_policy())
        statements.append(self._get_codebuild_policy())

        policy = {"Version": "2012-10-17",
                 "Statement": statements}

        return self.workflow.serialize(policy, json=False)

    def _get_stepf_policy_template_hash(self):
        statements = [self._get_log_policy()]
        statements.append(self._get_dynamodb_policy())
        statements.extend(self._get_s3_policies())
        statements.append(self._get_lambda_policy())
        statements.append(self._get_stepf_policy())

        policy = {"Version": "2012-10-17",
                 "Statement": statements}

        return self.workflow.serialize(policy, json=False)

    def _get_s3_bucket(self):
        suffix_id = self._determine_suffix_id()
        s3_bucket = f"ci-shared-{self.workflow.ci_environment}-{suffix_id}"

        return s3_bucket

    def _get_stepf_name(self):
        return f"{self.workflow.ci_environment}-codebuild-stepf-ci"

    def _get_stepf_arn(self):
        stepf_name = self._get_stepf_name()

        _info = self.workflow.get_resource(name=stepf_name,
                                       resource_type="step_function",
                                       match={"aws_account_id": os.environ["TARGET_AWS_ACCOUNT"]},
                                       must_be_one=True)[0]

        return _info["arn"]

    def _stepf(self, cloud_tags_hash):
        stepf_name = self._get_stepf_name()

        arguments = {
            "step_function_name": stepf_name,
            "ci_environment": self.workflow.ci_environment,
            "cloud_tags_hash": cloud_tags_hash,
            "aws_default_region": self.workflow.aws_default_region
        }

        human_description = f"Create step function {stepf_name}"

        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        self.workflow.codebuild_stepf_ci.insert(display=True,
                                            **inputargs)

        return

    def _lambda(self, cloud_tags_hash):
        self.workflow.set_parallel()

        s3_bucket = self._get_s3_bucket()
        policy_template_hash = self._get_policy_template_hash()
        base_env_vars_hash, webhook_env_vars_hash = self._get_env_vars_lambda_hashes()

        # The Lambda build child's own locks do not name this parent's
        # execgroup, so pass the locked full-form FQN, not the authored name.
        codebuild_ci_execgroup = self.workflow.get_locked_asset(
            execgroup=self.workflow.lambda_codebuild_ci.name)

        base_arguments = {
            "s3_bucket": s3_bucket,
            "runtime": self.workflow.runtime,
            "policy_template_hash": policy_template_hash,
            "manage_log_group": True,
            "lambda_env_vars_hash": base_env_vars_hash,
            "cloud_tags_hash": cloud_tags_hash,
            "aws_default_region": self.workflow.aws_default_region
        }

        if self.workflow.lambda_layers:
            base_arguments["lambda_layers"] = self.workflow.lambda_layers

        # Create webhook processing lambda
        lambda_name = f"{self.workflow.ci_environment}-process-webhook"
        handler = "app_webhook.handler"

        arguments = base_arguments.copy()
        arguments.update({
            "lambda_env_vars_hash": webhook_env_vars_hash,   # this is special for the processing of the webhook
            "lambda_name": lambda_name,
            "handler": handler,
            "config0_lambda_execgroup_name": codebuild_ci_execgroup
        })

        human_description = f"Create lambda function {lambda_name}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        self.workflow.py_lambda.insert(display=True, **inputargs)

        # Create other lambda functions
        lambda_params = {
            f"{self.workflow.ci_environment}-trigger-codebuild": ["app_codebuild.handler",
                                                              codebuild_ci_execgroup],
            f"{self.workflow.ci_environment}-pkgcode-to-s3": ["app_s3.handler",
                                                          codebuild_ci_execgroup],
            f"{self.workflow.ci_environment}-check-codebuild": ["app_check_build.handler",
                                                            codebuild_ci_execgroup]
        }

        for lambda_name, params in lambda_params.items():
            arguments = base_arguments.copy()
            arguments.update({
                "lambda_name": lambda_name,
                "handler": params[0],
                "config0_lambda_execgroup_name": params[1]
            })

            human_description = f"Create lambda function {lambda_name}"
            inputargs = {
                "arguments": arguments,
                "automation_phase": "infrastructure",
                "human_description": human_description
            }

            self.workflow.py_lambda.insert(display=True, **inputargs)

        self.workflow.unset_parallel()

    # job definitions are prefixed with run_
    def run_setup(self):
        self._setup_vars()
        self.workflow.verify_variables()
        cloud_tags_hash = self._set_cloud_tag_hash()

        # set parallel
        self.workflow.set_parallel()

        # create s3 buckets
        self._s3(cloud_tags_hash)

        # The state machine references function ARNs by name. Only the
        # trigger Lambda needs the installed state machine's ARN.
        self._dynamodb(cloud_tags_hash)
        self._stepf(cloud_tags_hash)

        return True

    def run_lambda_stepf(self):
        self._setup_vars()
        self.workflow.verify_variables()
        cloud_tags_hash = self._set_cloud_tag_hash()

        self._lambda(cloud_tags_hash)

        return True

    def run_trigger_stepf(self):
        self._setup_vars()
        self.workflow.verify_variables()
        cloud_tags_hash = self._set_cloud_tag_hash()

        s3_bucket = self._get_s3_bucket()
        stepf_arn = self._get_stepf_arn()

        arguments = {
            "s3_bucket": s3_bucket,
            "runtime": self.workflow.runtime,
            "policy_template_hash": self._get_stepf_policy_template_hash(),
            "manage_log_group": True,
            "lambda_env_vars_hash": self.workflow.serialize({
                "DYNAMODB_TABLE_RUNS": "ci-shared-runs",
                "DYNAMODB_TABLE_SETTINGS": "ci-shared-settings",
                "STATE_MACHINE_ARN": stepf_arn
            }, json=False),
            "cloud_tags_hash": cloud_tags_hash,
            "aws_default_region": self.workflow.aws_default_region
        }

        if self.workflow.lambda_layers:
            arguments["lambda_layers"] = self.workflow.lambda_layers

        lambda_name = f"{self.workflow.ci_environment}-lambda_trigger_stepf"
        handler = "app.handler"

        arguments.update({
            "lambda_name": lambda_name,
            "handler": handler,
            "config0_lambda_execgroup_name": self.workflow.get_locked_asset(
                execgroup=self.workflow.lambda_trigger_stepf.name)
        })

        human_description = f"Create lambda function {lambda_name}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        self.workflow.py_lambda.insert(display=True, **inputargs)

    def run_apigw(self):
        self._setup_vars()
        self.workflow.verify_variables()

        cloud_tags_hash = self._set_cloud_tag_hash()
        apigateway_name = f"ci-shared-{self.workflow.ci_environment}"

        # will trigger the lambda function that will trigger the step function
        lambda_name = f"{self.workflow.ci_environment}-lambda_trigger_stepf"

        arguments = {
            "apigateway_name": apigateway_name,
            "cloud_tags_hash": cloud_tags_hash,
            "lambda_name": lambda_name,
            "aws_default_region": self.workflow.aws_default_region
        }

        human_description = f"Create API gateway {apigateway_name}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return self.workflow.apigw.insert(display=True, **inputargs)

    def run_sns_subscription(self):
        self._setup_vars()
        self.workflow.verify_variables()

        lambda_name = f"{self.workflow.ci_environment}-check-codebuild"
        trigger = f"{self.workflow.ci_environment}-trigger-codebuild"
        topic_name = f"{self.workflow.ci_environment}-codebuild-complete-trigger"

        cloud_tags_hash = self._set_cloud_tag_hash()

        arguments = {
            "lambda_name": lambda_name,
            "initiator": f"{trigger}-lambda-role/{trigger}",
            "cloud_tags_hash": cloud_tags_hash,
            "topic_name": topic_name,
            "aws_default_region": self.workflow.aws_default_region
        }

        human_description = f"Create Codebuild SNS subscription for {self.workflow.ci_environment}"
        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return self.workflow.sns_subscription.insert(display=True, **inputargs)

    def run(self):
        self.add_job("setup")
        self.add_job("lambda_stepf")
        self.add_job("trigger_stepf")
        self.add_job("apigw")
        self.add_job("sns_subscription")

        return self.finalize_jobs()

    def schedule(self):
        sched = self.new_schedule()
        sched.job = "setup"
        sched.archive.run_timeout = 900
        sched.archive.timewait = 120
        sched.human_description = "Create S3 buckets, DynamoDB tables and the state machine"
        sched.on_success = ["lambda_stepf", "trigger_stepf"]
        self.add_schedule()

        sched = self.new_schedule()
        sched.job = "lambda_stepf"
        sched.archive.run_timeout = 1800
        sched.archive.timewait = 120
        sched.human_description = "Create the CodeBuild CI Lambda functions"
        sched.on_success = ["sns_subscription"]
        self.add_schedule()

        sched = self.new_schedule()
        sched.job = "trigger_stepf"
        sched.archive.run_timeout = 1800
        sched.archive.timewait = 120
        sched.human_description = "Create Lambda Trigger Step function"
        sched.on_success = ["apigw"]
        self.add_schedule()

        sched = self.new_schedule()
        sched.job = "apigw"
        sched.archive.run_timeout = 600
        sched.archive.timewait = 120
        sched.human_description = "Create apigateway"
        self.add_schedule()

        sched = self.new_schedule()
        sched.job = "sns_subscription"
        sched.archive.run_timeout = 600
        sched.archive.timewait = 120
        sched.human_description = "Create Codebuild Complete Trigger"
        self.add_schedule()

        return self.get_schedules()
