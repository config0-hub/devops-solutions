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
        self.parse.add_required(key="codebuild_name",
                                types="str")

        self.parse.add_required(key="git_repo",
                                types="str")

        self.parse.add_required(key="git_url",
                                types="str")

        self.parse.add_optional(key="slack_channel",
                                types="str")

        self.parse.add_optional(key="ecr_repository_uri",
                                types="str")

        self.parse.add_optional(key="ecr_repo_name",
                                types="str")

        self.parse.add_optional(key="docker_repository_uri",
                                types="str")

        self.parse.add_optional(key="docker_repo_name",
                                types="str")

        self.parse.add_optional(key="docker_username",
                                types="str")

        self.parse.add_optional(key="run_title",
                                types="str",
                                default="codebuild_ci")

        self.parse.add_optional(key="trigger_id",
                                types="str",
                                default="_random")

        self.parse.add_optional(key="privileged_mode",
                                types="bool",
                                default="true")

        self.parse.add_optional(key="image_type",
                                types="str",
                                default="LINUX_CONTAINER")

        self.parse.add_optional(key="build_image",
                                types="str",
                                default="aws/codebuild/standard:8.0")

        self.parse.add_optional(key="build_timeout",
                                types="int",
                                default="444")

        self.parse.add_optional(key="compute_type",
                                types="str",
                                default="BUILD_GENERAL1_SMALL")

        self.parse.add_optional(key="secret",
                                types="str",
                                default="_random")

        self.parse.add_optional(key="branch",
                                types="str",
                                default="master")

        self.parse.add_required(key="ci_environment")

        # this is required to make the buckets unique
        self.parse.add_optional(key="suffix_id",
                                types="str")

        self.parse.add_optional(key="suffix_length",
                                types="int",
                                default="4")

        self.parse.add_optional(key="docker_registry",
                                types="str",
                                default="ecr")

        self.parse.add_optional(key="cloud_tags_hash",
                                types="str")

        self.parse.add_optional(key="bucket_acl",
                                types="str",
                                default="private")

        self.parse.add_optional(key="bucket_expire_days",
                                types="int",
                                default="1")

        # VPC placement for the CodeBuild project: all three or none. Unset is
        # None, never the string "null", which is truthy in the rewrite.
        self.parse.add_optional(key="subnet_ids",
                                default=None)

        self.parse.add_optional(key="vpc_id",
                                default=None,
                                types="str")

        self.parse.add_optional(key="security_group_id",
                                default=None,
                                types="str")

        self.parse.add_optional(key="aws_default_region",
                                types="str",
                                default="us-east-1")

        # Add subworkflow
        self.workflow.add_subworkflow('config0-hub:::aws_storage::aws_ecr_repo')
        self.workflow.add_subworkflow('config0-hub:::aws_storage::aws_s3_bucket')
        self.workflow.add_subworkflow('config0-hub:::github::new_github_ssh_key')
        self.workflow.add_subworkflow('config0-hub:::aws_storage::aws_dynamodb_item', 'dynamodb')
        self.workflow.add_subworkflow('config0-hub:::aws_storage::aws_ssm_param')
        self.workflow.add_subworkflow('config0-hub:::aws::aws_codebuild')
        self.workflow.add_subworkflow('config0-hub:::github::github_webhook')

        self.workflow.init_subworkflows()

    def _determine_suffix_id(self):
        """
        Determine the suffix ID for resource naming.

        Returns:
            str: A lowercase suffix ID either from the workflow's suffix_id attribute
                or generated from the CI environment name
        """
        if self.workflow.get_attr("suffix_id"):
            return self.workflow.suffix_id.lower()

        return self.workflow.serialize(self.workflow.ci_environment, json=False)[0:int(self.workflow.suffix_length)].lower()

    def _get_api_url(self):
        """
        Retrieve the API Gateway URL for the CI environment.

        Returns:
            str: The complete API URL including the trigger ID

        Raises:
            Exception: If the API Gateway resource cannot be found
        """
        import os

        apigateway_name = f"ci-shared-{self.workflow.ci_environment}"

        _lookup = {"must_be_one": True,
                  "resource_type": "apigateway_restapi_lambda",
                  "provider": "aws",
                  "name": apigateway_name,
                  "match": {"aws_account_id": os.environ["TARGET_AWS_ACCOUNT"]}}

        results = self.workflow.get_resource(**_lookup)[0]

        return os.path.join(str(results["base_url"]), str(self.workflow.trigger_id))

    def _get_ssh_key_ssm_path(self):
        """
        Name of the SSM parameter holding the deploy key's private half.

        new_github_ssh_key (the setup job) makes the key pair through
        aws::ssh_key_pair: EC2 generates it and keeps the private half in SSM
        at /ec2/keypair/<key_pair_id>. The ssh_key_pair row names that
        parameter in private_key_ssm_path. This workflow passes the NAME on to
        the Lambdas (settings row "ssm_ssh_key") and to the CodeBuild project
        (buildspec parameter-store SSH_KEY); nothing here reads the key.

        Returns:
            str: the SSM parameter name, never the key

        Raises:
            ValueError: unless exactly one ssh_key_pair row matches
        """
        key_name = f"{self.workflow.codebuild_name}-codebuild-deploy-key"

        _lookup = {"must_be_one": True,
                  "resource_type": "ssh_key_pair",
                  "provider": "aws",
                  "name": key_name,
                  "match": {"aws_account_id": os.environ["TARGET_AWS_ACCOUNT"]}}

        return str(self.workflow.get_resource(**_lookup)[0]["private_key_ssm_path"])

    def _get_ecr_uri(self):
        """
        Get the ECR repository URI.

        Returns:
            str: The ECR repository URI

        Raises:
            Exception: If the ECR repository resource cannot be found
        """
        return self.workflow.get_resource(name=self.workflow.ecr_repo_name,
                                      resource_type="ecr_repo",
                                      provider="aws",
                                      match={"aws_account_id": os.environ["TARGET_AWS_ACCOUNT"]},
                                      must_exists=True,
                                      must_be_one=True)[0]["repository_uri"]

    def _set_codebuild_buckets(self):
        """
        Set the S3 bucket name for the CodeBuild build output.

        The name is unique through codebuild_name and suffix_id. The cache
        bucket is not named or made here: the codebuild execgroup's module
        makes it with the project and destroys it with the project
        (CON-101, decided 2026-10-17).
        """
        suffix_id = self._determine_suffix_id()

        self.s3_bucket_output = f"{self.workflow.codebuild_name}-codebuild-{suffix_id}-output"

    def _webhook(self):
        """
        Configure GitHub webhook for the CodeBuild project.

        Creates a webhook in the GitHub repository that triggers the CodeBuild
        project when code changes are pushed.

        Returns:
            dict: Result of webhook creation
        """
        _name = f"config0-codebuild-{self.workflow.ci_environment}-{self.workflow.codebuild_name}"

        _url = self._get_api_url()

        arguments = {
            "repo": self.workflow.git_repo,
            "secret": self.workflow.secret,
            "name": _name,
            "url": _url
        }

        human_description = f'Create Github webhook for codebuild "{self.workflow.codebuild_name}"'
        inputargs = {"arguments": arguments,
                    "automation_phase": "continuous_delivery",
                    "human_description": human_description}

        return self.workflow.github_webhook.insert(display=True, **inputargs)

    def run_setup(self):
        """
        Initialize and run the setup phase of the CodeBuild project.

        Sets up ECR repository, SSH deployment keys, and S3 buckets.

        Returns:
            dict: Result of S3 bucket creation
        """
        self.workflow.init_variables()
        self._eval_inputvars()
        self.workflow.verify_variables()
        self.workflow.set_parallel()

        # the repository is made only when the user names one; with
        # ecr_repository_uri alone there is nothing to make
        if self.workflow.get_attr("ecr_repo_name"):
            self._add_ecr_repo()
        self._sshdeploy()
        return self._s3()

    def run_connect_repo(self):
        """Install the webhook only after a push can start a build."""
        self.workflow.init_variables()
        self._eval_inputvars()
        self.workflow.verify_variables()
        self._set_ssm_keys()

        # Settings and the buildspec only need the parameter names. Keep the
        # webhook in this job so it uses the same trigger_id and secret.
        self.workflow.set_parallel()
        self._dynamodb()
        self._ssm()
        self._codebuild()
        self.workflow.unset_parallel()
        return self._webhook()

    def _add_ecr_repo(self):
        arguments = {
            "ecr_repo": self.workflow.ecr_repo_name,
            "aws_default_region": self.workflow.aws_default_region
        }

        human_description = 'Create ecr repo if it does not exist'

        inputargs = {"arguments": arguments,
                    "automation_phase": "continuous_delivery",
                    "human_description": human_description}

        self.workflow.aws_ecr_repo.insert(display=True, **inputargs)

    def _s3(self):
        if "_" in self.workflow.get_attr("codebuild_name"):
            msg = "Cannot use underscores (Only hyphens) in the codebuild_name"
            raise Exception(msg)

        self._set_codebuild_buckets()

        arguments = {
            "bucket": self.s3_bucket_output,
            "acl": self.workflow.bucket_acl,
            "expire_days": self.workflow.bucket_expire_days,
            "force_destroy": "true",
            "enable_lifecycle": "true",
            "aws_default_region": self.workflow.aws_default_region
        }

        if self.workflow.get_attr("cloud_tags_hash"):
            arguments["cloud_tags_hash"] = self.workflow.cloud_tags_hash

        human_description = f'Create s3 bucket "{self.s3_bucket_output}" output'
        inputargs = {"arguments": arguments,
                    "automation_phase": "continuous_delivery",
                    "human_description": human_description}

        return self.workflow.aws_s3_bucket.insert(display=True, **inputargs)

    def _sshdeploy(self):
        # The key pair (EC2 keeps the private half in SSM) and the read-only
        # repository deploy key. See _get_ssh_key_ssm_path for how the
        # parameter name reaches the Lambdas and the CodeBuild project.
        key_name = f"{self.workflow.codebuild_name}-codebuild-deploy-key"

        arguments = {
            "key_name": key_name,
            "aws_default_region": self.workflow.aws_default_region,
            "repo": self.workflow.git_repo
        }

        human_description = f'Create deploy key "{key_name}"'
        inputargs = {"arguments": arguments,
                    "automation_phase": "continuous_delivery",
                    "human_description": human_description}

        return self.workflow.new_github_ssh_key.insert(display=True,
                                                   **inputargs)

    # dup 3453254
    def _set_slack_webhook(self):
        """
        Set the Slack webhook URL for notifications.

        This method retrieves the Slack webhook URL from input variables and stores it
        in the workflow's variables for later use.
        """
        if self.workflow.inputvars.get("slack_webhook_b64"):
            self.workflow.set_variable("slack_webhook_hash",
                                       self.workflow.inputvars.get("slack_webhook_b64"),
                                       tags="tf_sensitive",
                                       types="str")
        elif self.workflow.inputvars.get("slack_webhook_hash"):
            self.workflow.set_variable("slack_webhook_hash",
                                       self.workflow.inputvars.get("slack_webhook_hash"),
                                       tags="tf_sensitive",
                                       types="str")
        else:
            self.workflow.set_variable("slack_webhook_hash",
                                       None,
                                       tags="tf_sensitive",
                                       types="str")

    def _eval_inputvars(self):
        self._set_slack_webhook()

        self.workflow.set_variable("docker_token",
                                   self.workflow.inputvars.get("docker_token"),
                                   tags="tf_sensitive",
                                   types="str")

    def _ssm(self) -> None:
        """Upload only the optional credentials. EC2 already stores the deploy key."""

        if self.workflow.get_attr("docker_token"):
            arguments = {
                "ssm_key": self.workflow.ssm_docker_token,
                "ssm_value": self.workflow.docker_token,
                "aws_default_region": self.workflow.aws_default_region
            }

            inputargs = {
                "arguments": arguments,
                "automation_phase": "continuous_delivery",
                "human_description": "Upload docker token to ssm"
            }

            self.workflow.aws_ssm_param.insert(display=True, **inputargs)

        if self.workflow.get_attr("slack_webhook_hash"):
            arguments = {
                "ssm_key": self.workflow.ssm_slack_webhook_hash,
                "ssm_value": self.workflow.slack_webhook_hash,
                "aws_default_region": self.workflow.aws_default_region
            }

            inputargs = {
                "arguments": arguments,
                "automation_phase": "continuous_delivery",
                "human_description": "Upload slack webhook url to ssm"
            }

            self.workflow.aws_ssm_param.insert(display=True, **inputargs)

    def _get_s3_bucket(self):
        suffix_id = self._determine_suffix_id()
        return f"ci-shared-{self.workflow.ci_environment}-{suffix_id}"

    def _set_docker_items(self, item):

        ecr_uri = None

        if self.workflow.get_attr("ssm_docker_token"):
            item["ssm_docker_token"] = {"S": str(self.workflow.ssm_docker_token)}

        # determine docker repository uri
        if self.workflow.get_attr("docker_username"):
            item["docker_username"] = {"S": str(self.workflow.docker_username)}

        if self.workflow.get_attr("ecr_repository_uri"):
            item["ecr_repository_uri"] = {
                "S": str(self.workflow.ecr_repository_uri)
            }
            ecr_uri = self.workflow.ecr_repository_uri
        elif self.workflow.get_attr("ecr_repo_name"):
            # ecr is primary and should be set
            ecr_uri = self._get_ecr_uri()
            item["ecr_repository_uri"] = {"S": str(ecr_uri)}

        if not ecr_uri:
            failed_message = "need to specify either ecr_repository_uri or ecr_repo_name to look up"
            raise Exception(failed_message)

        # if ecr_repo_name not set, we take it from the ecr_repository_uri
        if self.workflow.get_attr("ecr_repo_name"):
            item["ecr_repo_name"] = {"S": str(self.workflow.ecr_repo_name)}
        else:
            item["ecr_repo_name"] = {"S": ecr_uri.split("/", 1)[-1]}

        # if docker_repository_uri not set, we set to ecr_repository_uri
        if self.workflow.get_attr("docker_repository_uri"):
            item["docker_repository_uri"] = {
                "S": str(self.workflow.docker_repository_uri)}
        elif ecr_uri:
            item["docker_repository_uri"] = item["ecr_repository_uri"]

        if self.workflow.get_attr("docker_repo_name"):
            item["docker_repo_name"] = {"S": str(self.workflow.docker_repo_name)}
        elif self.workflow.docker_registry == "dockerhub":
            # The Docker Hub build adds docker_username before the repository name.
            item["docker_repo_name"] = {"S": item["docker_repository_uri"]["S"].rsplit("/", 1)[-1]}
        else:
            item["docker_repo_name"] = {"S": item["docker_repository_uri"]["S"].split("/", 1)[-1]}

    def _get_dynamodb_item(self):
        """
        Generate the DynamoDB item for storing CodeBuild configuration.

        Creates a complete configuration item including:
        - Build settings
        - Repository information
        - Credentials and tokens
        - S3 bucket configurations

        Returns:
            str: Base64 encoded DynamoDB item
        """
        suffix_id = self._determine_suffix_id()

        s3_bucket = self._get_s3_bucket()
        s3_bucket_tmp = f"{s3_bucket}-tmp"

        self._set_codebuild_buckets()

        item = {
            "_id": {"S": str(self.workflow.trigger_id)},
            "ci_environment": {"S": str(self.workflow.ci_environment)},
            "codebuild_name": {"S": str(self.workflow.codebuild_name)},
            "git_repo": {"S": str(self.workflow.git_repo)},
            "git_url": {"S": str(self.workflow.git_url)},
            "privileged_mode": {"S": str(self.workflow.privileged_mode)},
            "image_type": {"S": str(self.workflow.image_type)},
            "build_image": {"S": str(self.workflow.build_image)},
            "build_timeout": {"S": str(self.workflow.build_timeout)},
            "compute_type": {"S": str(self.workflow.compute_type)},
            "docker_registry": {"S": str(self.workflow.docker_registry)},
            "aws_default_region": {"S": str(self.workflow.aws_default_region)},
            "trigger_id": {"S": str(self.workflow.trigger_id)},
            "secret": {"S": str(self.workflow.secret)},
            "ssm_ssh_key": {"S": str(self.workflow.ssm_ssh_key)},
            "s3_bucket": {"S": str(s3_bucket)},
            "s3_bucket_tmp": {"S": str(s3_bucket_tmp)},
            "s3_bucket_output": {"S": str(self.s3_bucket_output)},
            "suffix_id": {"S": str(suffix_id)},
            "saas_env": {"S": str(self.workflow.saas_env)},
            "branch": {"S": str(self.workflow.branch)},
            "run_title": {"S": str(self.workflow.run_title)}
            }

        # additional credentials
        if self.workflow.get_attr("ssm_slack_webhook_hash"):
            item["ssm_slack_webhook_hash"] = {
                "S": str(self.workflow.ssm_slack_webhook_hash)}

        if self.workflow.get_attr("slack_channel"):
            item["slack_channel"] = {"S": str(self.workflow.slack_channel)}

        self._set_docker_items(item)

        if self.workflow.sched_name:
            item["sched_name"] = {"S": str(self.workflow.sched_name)}
            item["job_name"] = {"S": str(self.workflow.sched_name)}

        if self.workflow.schedule_id:
            item["schedule_id"] = {"S": str(self.workflow.schedule_id)}

        # The run's own run_definition: a Workflow built-in (CONFIG0_RUN_DEFINITION_ID), never
        # a declared argument - the runtime refuses that declaration.
        item["run_definition_id"] = {"S": str(self.workflow.run_definition_id)}

        if self.workflow.job_instance_id:
            item["job_instance_id"] = {"S": str(self.workflow.job_instance_id)}

        if self.workflow.cluster:
            item["cluster"] = {"S": str(self.workflow.cluster)}
            item["run_definition"] = {"S": str(self.workflow.cluster)}

        item["sched_type"] = {"S": "build"}

        return self.workflow.serialize(item, json=False)

    def _set_ssm_keys(self):
        self.workflow.set_variable("ssm_docker_token", None)
        self.workflow.set_variable("ssm_slack_webhook_hash", None)

        # EC2's parameter for the deploy key, read off the ssh_key_pair row.
        self.workflow.set_variable("ssm_ssh_key",
                                   self._get_ssh_key_ssm_path())

        if self.workflow.get_attr("docker_token"):
            self.workflow.set_variable("ssm_docker_token",
                                       f"/codebuild/{self.workflow.codebuild_name}/config0/docker_token")

        if self.workflow.get_attr("slack_webhook_hash"):
            self.workflow.set_variable("ssm_slack_webhook_hash",
                                       f"/codebuild/{self.workflow.codebuild_name}/config0/slack_webhook_hash")

    def _dynamodb(self):
        table_name = "ci-shared-settings"
        item_hash = self._get_dynamodb_item()

        arguments = {
            "table_name": table_name,
            "hash_key": "_id",
            "item_hash": item_hash,
            "aws_default_region": self.workflow.aws_default_region
        }

        human_description = f'Add setting item for codebuild name {self.workflow.codebuild_name}'
        inputargs = {
            "arguments": arguments,
            "automation_phase": "continuous_delivery",
            "human_description": human_description
        }

        return self.workflow.dynamodb.insert(display=True, **inputargs)

    def _codebuild(self) -> dict:
        """
        Create and configure the AWS CodeBuild project.

        Sets up:
        - Build environment variables
        - SSM parameter mappings
        - S3 bucket configurations
        - VPC settings (if provided)

        Returns:
            dict: Result of CodeBuild project creation
        """
        ssm_params = {"SSH_KEY": self.workflow.ssm_ssh_key}

        if self.workflow.get_attr("ssm_docker_token"):
            ssm_params["DOCKER_TOKEN"] = self.workflow.ssm_docker_token

        if self.workflow.get_attr("ssm_slack_webhook_hash"):
            ssm_params["SLACK_WEBHOOK_HASH"] = self.workflow.ssm_slack_webhook_hash

        codebuild_env_vars = {"GIT_URL": self.workflow.git_url}

        arguments = {
            "docker_registry": self.workflow.docker_registry,
            "privileged_mode": str(self.workflow.privileged_mode).lower(),
            "image_type": self.workflow.image_type,
            "build_image": self.workflow.build_image,
            "build_timeout": str(self.workflow.build_timeout),
            "compute_type": self.workflow.compute_type,
            "ssm_params_hash": self.workflow.serialize(ssm_params, json=False),
            "codebuild_env_vars_hash": self.workflow.serialize(codebuild_env_vars, json=False),
            "aws_default_region": self.workflow.aws_default_region,
            "codebuild_name": self.workflow.codebuild_name
        }

        if self.workflow.get_attr("cloud_tags_hash"):
            arguments["cloud_tags_hash"] = self.workflow.cloud_tags_hash

        if self.workflow.get_attr("subnet_ids"):
            arguments["subnet_ids"] = self.workflow.subnet_ids

        if self.workflow.get_attr("vpc_id"):
            arguments["vpc_id"] = self.workflow.vpc_id

        if self.workflow.get_attr("security_group_id"):
            arguments["security_group_id"] = self.workflow.security_group_id

        # using tmp bucket for logs
        self._set_codebuild_buckets()

        arguments.update({
            "s3_bucket": f"{self._get_s3_bucket()}-tmp",
            "s3_bucket_output": self.s3_bucket_output
            })

        human_description = f'Create Codebuild project "{self.workflow.codebuild_name}"'

        inputargs = {
            "arguments": arguments,
            "automation_phase": "continuous_delivery",
            "human_description": human_description
        }

        return self.workflow.aws_codebuild.insert(display=True, **inputargs)

    def run(self):
        self.add_job("setup")
        self.add_job("connect_repo")

        return self.finalize_jobs()

    def schedule(self):
        sched = self.new_schedule()
        sched.job = "setup"
        sched.archive.run_timeout = 1800
        sched.archive.timewait = 120
        sched.human_description = "Setup Basic for Codebuild"
        sched.on_success = ["connect_repo"]
        self.add_schedule()

        sched = self.new_schedule()
        sched.job = "connect_repo"
        sched.archive.run_timeout = 2700
        sched.archive.timewait = 120
        sched.human_description = "Configure the CodeBuild project and connect the GitHub webhook"
        self.add_schedule()

        return self.get_schedules()
