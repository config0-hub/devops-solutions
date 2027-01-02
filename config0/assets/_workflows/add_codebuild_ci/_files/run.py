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
        self._common_inputs_declared = False
        wf = self.wf
        wf.add_subworkflow('config0-hub:::aws_storage::aws_ecr_repo')
        wf.add_subworkflow('config0-hub:::aws_storage::aws_s3_bucket')
        wf.add_subworkflow('config0-hub:::github::new_github_ssh_key')
        wf.add_subworkflow('config0-hub:::aws_storage::aws_dynamodb_item', 'dynamodb')
        wf.add_subworkflow('config0-hub:::aws_storage::aws_ssm_param')
        wf.add_subworkflow('config0-hub:::aws::aws_codebuild')
        wf.add_subworkflow('config0-hub:::github::github_webhook')

    def _declare_common_inputs(self):
        # An unfiltered run must generate the trigger ID and secret only once.
        if self._common_inputs_declared:
            return
        wf = self.wf
        wf.required("codebuild_name", types="str")
        wf.required("git_repo", types="str")
        wf.required("git_url", types="str")
        wf.optional("slack_channel", types="str")
        wf.optional("ecr_repository_uri", types="str")
        wf.optional("ecr_repo_name", types="str")
        wf.optional("docker_repository_uri", types="str")
        wf.optional("docker_repo_name", types="str")
        wf.optional("docker_username", types="str")

        wf.optional("run_title", types="str", default="codebuild_ci")
        wf.optional("trigger_id", types="str", default="_random")
        wf.optional("privileged_mode", types="bool", default="true")
        wf.optional("image_type", types="str", default="LINUX_CONTAINER")
        wf.optional("build_image", types="str", default="aws/codebuild/standard:8.0")
        wf.optional("build_timeout", types="int", default="444")
        wf.optional("compute_type", types="str", default="BUILD_GENERAL1_SMALL")
        wf.optional("secret", types="str", default="_random")
        wf.optional("branch", types="str", default="master")

        wf.required("ci_environment")

        # this is required to make the buckets unique
        wf.optional("suffix_id", types="str")
        wf.optional("suffix_length", types="int", default="4")
        wf.optional("docker_registry", types="str", default="ecr")
        wf.optional("cloud_tags_hash", types="str")
        wf.optional("bucket_acl", types="str", default="private")
        wf.optional("bucket_expire_days", types="int", default="1")

        # VPC placement for the CodeBuild project: all three or none. Unset is
        # None, never the string "null", which is truthy in the rewrite.
        wf.optional("subnet_ids", default=None)
        wf.optional("vpc_id", default=None, types="str")
        wf.optional("security_group_id", default=None, types="str")
        wf.optional("aws_default_region", types="str", default="us-east-1")

        self._common_inputs_declared = True

    def _determine_suffix_id(self):
        """
        Determine the suffix ID for resource naming.

        Returns:
            str: A lowercase suffix ID either from the workflow's suffix_id attribute
                or generated from the CI environment name
        """
        wf = self.wf
        if wf.get_attr("suffix_id"):
            return wf.vars.suffix_id.lower()

        return wf.serialize(wf.vars.ci_environment, json=False)[0:int(wf.vars.suffix_length)].rstrip("=").lower()

    def _get_api_url(self):
        """
        Retrieve the API Gateway URL for the CI environment.

        Returns:
            str: The complete API URL including the trigger ID

        Raises:
            Exception: If the API Gateway resource cannot be found
        """
        import os

        wf = self.wf
        apigateway_name = f"ci-shared-{wf.vars.ci_environment}"

        _lookup = {"must_be_one": True,
                  "resource_type": "apigateway_restapi_lambda",
                  "provider": "aws",
                  "name": apigateway_name,
                  "match": {"aws_account_id": os.environ["TARGET_AWS_ACCOUNT"]}}

        results = wf.get_resource(**_lookup)[0]

        return os.path.join(str(results["base_url"]), str(wf.vars.trigger_id))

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
        wf = self.wf
        key_name = f"{wf.vars.codebuild_name}-codebuild-deploy-key"

        _lookup = {"must_be_one": True,
                  "resource_type": "ssh_key_pair",
                  "provider": "aws",
                  "name": key_name,
                  "match": {"aws_account_id": os.environ["TARGET_AWS_ACCOUNT"]}}

        return str(wf.get_resource(**_lookup)[0]["private_key_ssm_path"])

    def _get_ecr_uri(self):
        """
        Get the ECR repository URI.

        Returns:
            str: The ECR repository URI

        Raises:
            Exception: If the ECR repository resource cannot be found
        """
        wf = self.wf
        return wf.get_resource(
            name=wf.vars.ecr_repo_name,
            resource_type="ecr_repo",
            provider="aws",
            match={"aws_account_id": os.environ["TARGET_AWS_ACCOUNT"]},
            must_exists=True,
            must_be_one=True,
        )[0]["repository_uri"]

    def _set_codebuild_buckets(self):
        """
        Set the S3 bucket name for the CodeBuild build output.

        The name is unique through codebuild_name and suffix_id. The cache
        bucket is not named or made here: the codebuild execgroup's module
        makes it with the project and destroys it with the project
        (CON-101, decided 2026-10-17).
        """
        wf = self.wf
        suffix_id = self._determine_suffix_id()

        self.s3_bucket_output = f"{wf.vars.codebuild_name}-codebuild-{suffix_id}-output"

    def _webhook(self):
        """
        Configure GitHub webhook for the CodeBuild project.

        Creates a webhook in the GitHub repository that triggers the CodeBuild
        project when code changes are pushed.

        Returns:
            dict: Result of webhook creation
        """
        wf = self.wf
        _name = f"config0-codebuild-{wf.vars.ci_environment}-{wf.vars.codebuild_name}"

        _url = self._get_api_url()

        arguments = {
            "repo": wf.vars.git_repo,
            "secret": wf.vars.secret,
            "name": _name,
            "url": _url
        }

        human_description = f'Create Github webhook for codebuild "{wf.vars.codebuild_name}"'
        inputargs = {"arguments": arguments,
                    "automation_phase": "continuous_delivery",
                    "human_description": human_description}

        return wf.workflows.github_webhook.insert(display=True, **inputargs)

    def run_setup(self):
        """
        Initialize and run the setup phase of the CodeBuild project.

        Sets up ECR repository, SSH deployment keys, and S3 buckets.

        Returns:
            dict: Result of S3 bucket creation
        """
        wf = self.wf
        self._declare_common_inputs()
        self._eval_inputvars()
        wf.verify_variables()
        wf.set_parallel()

        # the repository is made only when the user names one; with
        # ecr_repository_uri alone there is nothing to make
        if wf.get_attr("ecr_repo_name"):
            self._add_ecr_repo()
        self._sshdeploy()
        return self._s3()

    def run_connect_repo(self):
        """Install the webhook only after a push can start a build."""
        wf = self.wf
        self._declare_common_inputs()
        self._eval_inputvars()
        wf.verify_variables()
        self._set_ssm_keys()

        # Settings and the buildspec only need the parameter names. Keep the
        # webhook in this job so it uses the same trigger_id and secret.
        wf.set_parallel()
        self._dynamodb()
        self._ssm()
        self._codebuild()
        wf.unset_parallel()
        return self._webhook()

    def _add_ecr_repo(self):
        wf = self.wf
        arguments = {
            "ecr_repo": wf.vars.ecr_repo_name,
            "aws_default_region": wf.vars.aws_default_region
        }

        human_description = 'Create ecr repo if it does not exist'

        inputargs = {"arguments": arguments,
                    "automation_phase": "continuous_delivery",
                    "human_description": human_description}

        wf.workflows.aws_ecr_repo.insert(display=True, **inputargs)

    def _s3(self):
        wf = self.wf
        if "_" in wf.get_attr("codebuild_name"):
            msg = "Cannot use underscores (Only hyphens) in the codebuild_name"
            raise Exception(msg)

        self._set_codebuild_buckets()

        arguments = {
            "bucket": self.s3_bucket_output,
            "acl": wf.vars.bucket_acl,
            "expire_days": wf.vars.bucket_expire_days,
            "force_destroy": "true",
            "enable_lifecycle": "true",
            "aws_default_region": wf.vars.aws_default_region
        }

        if wf.get_attr("cloud_tags_hash"):
            arguments["cloud_tags_hash"] = wf.vars.cloud_tags_hash

        human_description = f'Create s3 bucket "{self.s3_bucket_output}" output'
        inputargs = {"arguments": arguments,
                    "automation_phase": "continuous_delivery",
                    "human_description": human_description}

        return wf.workflows.aws_s3_bucket.insert(display=True, **inputargs)

    def _sshdeploy(self):
        wf = self.wf
        # The key pair (EC2 keeps the private half in SSM) and the read-only
        # repository deploy key. See _get_ssh_key_ssm_path for how the
        # parameter name reaches the Lambdas and the CodeBuild project.
        key_name = f"{wf.vars.codebuild_name}-codebuild-deploy-key"

        arguments = {
            "key_name": key_name,
            "aws_default_region": wf.vars.aws_default_region,
            "repo": wf.vars.git_repo
        }

        human_description = f'Create deploy key "{key_name}"'
        inputargs = {"arguments": arguments,
                    "automation_phase": "continuous_delivery",
                    "human_description": human_description}

        return wf.workflows.new_github_ssh_key.insert(display=True, **inputargs)

    # dup 3453254
    def _set_slack_webhook(self):
        """
        Set the Slack webhook URL for notifications.

        This method retrieves the Slack webhook URL from input variables and stores it
        in the workflow's variables for later use.
        """
        wf = self.wf
        if wf.inputvars.get("slack_webhook_b64"):
            wf.set_variable(
                "slack_webhook_hash", wf.inputvars.get("slack_webhook_b64"), tags="tf_sensitive", types="str"
            )
        elif wf.inputvars.get("slack_webhook_hash"):
            wf.set_variable(
                "slack_webhook_hash", wf.inputvars.get("slack_webhook_hash"), tags="tf_sensitive", types="str"
            )
        else:
            wf.set_variable("slack_webhook_hash", None, tags="tf_sensitive", types="str")

    def _eval_inputvars(self):
        wf = self.wf
        self._set_slack_webhook()

        wf.set_variable(
            "docker_token", wf.inputvars.get("docker_token"), tags="tf_sensitive", types="str"
        )

    def _ssm(self) -> None:
        """Upload only the optional credentials. EC2 already stores the deploy key."""
        wf = self.wf
        if wf.get_attr("docker_token"):
            arguments = {
                "ssm_key": wf.vars.ssm_docker_token,
                "ssm_value": wf.vars.docker_token,
                "aws_default_region": wf.vars.aws_default_region
            }

            inputargs = {
                "arguments": arguments,
                "automation_phase": "continuous_delivery",
                "human_description": "Upload docker token to ssm"
            }

            wf.workflows.aws_ssm_param.insert(display=True, **inputargs)

        if wf.get_attr("slack_webhook_hash"):
            arguments = {
                "ssm_key": wf.vars.ssm_slack_webhook_hash,
                "ssm_value": wf.vars.slack_webhook_hash,
                "aws_default_region": wf.vars.aws_default_region
            }

            inputargs = {
                "arguments": arguments,
                "automation_phase": "continuous_delivery",
                "human_description": "Upload slack webhook url to ssm"
            }

            wf.workflows.aws_ssm_param.insert(display=True, **inputargs)

    def _get_s3_bucket(self):
        wf = self.wf
        suffix_id = self._determine_suffix_id()
        return f"ci-shared-{wf.vars.ci_environment}-{suffix_id}"

    def _set_docker_items(self, item):
        wf = self.wf
        ecr_uri = None

        if wf.get_attr("ssm_docker_token"):
            item["ssm_docker_token"] = {"S": str(wf.vars.ssm_docker_token)}

        # determine docker repository uri
        if wf.get_attr("docker_username"):
            item["docker_username"] = {"S": str(wf.vars.docker_username)}

        if wf.get_attr("ecr_repository_uri"):
            item["ecr_repository_uri"] = {
                "S": str(wf.vars.ecr_repository_uri)
            }
            ecr_uri = wf.vars.ecr_repository_uri
        elif wf.get_attr("ecr_repo_name"):
            # ecr is primary and should be set
            ecr_uri = self._get_ecr_uri()
            item["ecr_repository_uri"] = {"S": str(ecr_uri)}

        if not ecr_uri:
            failed_message = "need to specify either ecr_repository_uri or ecr_repo_name to look up"
            raise Exception(failed_message)

        # if ecr_repo_name not set, we take it from the ecr_repository_uri
        if wf.get_attr("ecr_repo_name"):
            item["ecr_repo_name"] = {"S": str(wf.vars.ecr_repo_name)}
        else:
            item["ecr_repo_name"] = {"S": ecr_uri.split("/", 1)[-1]}

        # if docker_repository_uri not set, we set to ecr_repository_uri
        if wf.get_attr("docker_repository_uri"):
            item["docker_repository_uri"] = {
                "S": str(wf.vars.docker_repository_uri)}
        elif ecr_uri:
            item["docker_repository_uri"] = item["ecr_repository_uri"]

        if wf.get_attr("docker_repo_name"):
            item["docker_repo_name"] = {"S": str(wf.vars.docker_repo_name)}
        elif wf.vars.docker_registry == "dockerhub":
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
        wf = self.wf
        suffix_id = self._determine_suffix_id()

        s3_bucket = self._get_s3_bucket()
        s3_bucket_tmp = f"{s3_bucket}-tmp"

        self._set_codebuild_buckets()

        item = {
            "_id": {"S": str(wf.vars.trigger_id)},
            "ci_environment": {"S": str(wf.vars.ci_environment)},
            "codebuild_name": {"S": str(wf.vars.codebuild_name)},
            "git_repo": {"S": str(wf.vars.git_repo)},
            "git_url": {"S": str(wf.vars.git_url)},
            "privileged_mode": {"S": str(wf.vars.privileged_mode)},
            "image_type": {"S": str(wf.vars.image_type)},
            "build_image": {"S": str(wf.vars.build_image)},
            "build_timeout": {"S": str(wf.vars.build_timeout)},
            "compute_type": {"S": str(wf.vars.compute_type)},
            "docker_registry": {"S": str(wf.vars.docker_registry)},
            "aws_default_region": {"S": str(wf.vars.aws_default_region)},
            "trigger_id": {"S": str(wf.vars.trigger_id)},
            "secret": {"S": str(wf.vars.secret)},
            "ssm_ssh_key": {"S": str(wf.vars.ssm_ssh_key)},
            "s3_bucket": {"S": str(s3_bucket)},
            "s3_bucket_tmp": {"S": str(s3_bucket_tmp)},
            "s3_bucket_output": {"S": str(self.s3_bucket_output)},
            "suffix_id": {"S": str(suffix_id)},
            "saas_env": {"S": str(wf.saas_env)},
            "branch": {"S": str(wf.vars.branch)},
            "run_title": {"S": str(wf.vars.run_title)}
            }

        # additional credentials
        if wf.get_attr("ssm_slack_webhook_hash"):
            item["ssm_slack_webhook_hash"] = {
                "S": str(wf.vars.ssm_slack_webhook_hash)}

        if wf.get_attr("slack_channel"):
            item["slack_channel"] = {"S": str(wf.vars.slack_channel)}

        self._set_docker_items(item)

        if wf.sched_name:
            item["sched_name"] = {"S": str(wf.sched_name)}
            item["job_name"] = {"S": str(wf.sched_name)}

        if wf.schedule_id:
            item["schedule_id"] = {"S": str(wf.schedule_id)}

        # The run's own run_definition: a Workflow built-in (CONFIG0_RUN_DEFINITION_ID), never
        # a declared argument - the runtime refuses that declaration.
        item["run_definition_id"] = {"S": str(wf.run_definition_id)}

        if wf.job_instance_id:
            item["job_instance_id"] = {"S": str(wf.job_instance_id)}

        if wf.cluster:
            item["cluster"] = {"S": str(wf.cluster)}
            item["run_definition"] = {"S": str(wf.cluster)}

        item["sched_type"] = {"S": "build"}

        return wf.serialize(item, json=False)

    def _set_ssm_keys(self):
        wf = self.wf
        wf.set_variable("ssm_docker_token", None)
        wf.set_variable("ssm_slack_webhook_hash", None)

        # EC2's parameter for the deploy key, read off the ssh_key_pair row.
        wf.set_variable("ssm_ssh_key", self._get_ssh_key_ssm_path())

        if wf.get_attr("docker_token"):
            wf.set_variable("ssm_docker_token", f"/codebuild/{wf.vars.codebuild_name}/config0/docker_token")

        if wf.get_attr("slack_webhook_hash"):
            wf.set_variable(
                "ssm_slack_webhook_hash", f"/codebuild/{wf.vars.codebuild_name}/config0/slack_webhook_hash"
            )

    def _dynamodb(self):
        wf = self.wf
        table_name = "ci-shared-settings"
        item_hash = self._get_dynamodb_item()

        arguments = {
            "table_name": table_name,
            "hash_key": "_id",
            "item_hash": item_hash,
            "aws_default_region": wf.vars.aws_default_region
        }

        human_description = f'Add setting item for codebuild name {wf.vars.codebuild_name}'
        inputargs = {
            "arguments": arguments,
            "automation_phase": "continuous_delivery",
            "human_description": human_description
        }

        return wf.workflows.dynamodb.insert(display=True, **inputargs)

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
        wf = self.wf
        ssm_params = {"SSH_KEY": wf.vars.ssm_ssh_key}

        if wf.get_attr("ssm_docker_token"):
            ssm_params["DOCKER_TOKEN"] = wf.vars.ssm_docker_token

        if wf.get_attr("ssm_slack_webhook_hash"):
            ssm_params["SLACK_WEBHOOK_HASH"] = wf.vars.ssm_slack_webhook_hash

        codebuild_env_vars = {"GIT_URL": wf.vars.git_url}

        arguments = {
            "docker_registry": wf.vars.docker_registry,
            "privileged_mode": str(wf.vars.privileged_mode).lower(),
            "image_type": wf.vars.image_type,
            "build_image": wf.vars.build_image,
            "build_timeout": str(wf.vars.build_timeout),
            "compute_type": wf.vars.compute_type,
            "ssm_params_hash": wf.serialize(ssm_params, json=False),
            "codebuild_env_vars_hash": wf.serialize(codebuild_env_vars, json=False),
            "aws_default_region": wf.vars.aws_default_region,
            "codebuild_name": wf.vars.codebuild_name
        }

        if wf.get_attr("cloud_tags_hash"):
            arguments["cloud_tags_hash"] = wf.vars.cloud_tags_hash

        if wf.get_attr("subnet_ids"):
            arguments["subnet_ids"] = wf.vars.subnet_ids

        if wf.get_attr("vpc_id"):
            arguments["vpc_id"] = wf.vars.vpc_id

        if wf.get_attr("security_group_id"):
            arguments["security_group_id"] = wf.vars.security_group_id

        # using tmp bucket for logs
        self._set_codebuild_buckets()

        arguments.update({
            "s3_bucket": f"{self._get_s3_bucket()}-tmp",
            "s3_bucket_output": self.s3_bucket_output
            })

        human_description = f'Create Codebuild project "{wf.vars.codebuild_name}"'

        inputargs = {
            "arguments": arguments,
            "automation_phase": "continuous_delivery",
            "human_description": human_description
        }

        return wf.workflows.aws_codebuild.insert(display=True, **inputargs)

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
