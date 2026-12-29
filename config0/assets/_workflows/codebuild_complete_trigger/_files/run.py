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

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    """Route CodeBuild completion events through SNS to a Lambda function."""
    workflow = newWorkflow(workflowargs)

    workflow.parse.add_required(key="topic_name",
                                tags="tfvar",
                                types="str")

    workflow.parse.add_required(key="lambda_name",
                                tags="tfvar",
                                types="str")

    workflow.parse.add_optional(key="initiator",
                                tags="tfvar",
                                types="str")

    workflow.parse.add_optional(key="aws_default_region",
                                default="us-east-1",
                                tags="tfvar,resource,db,tf_exec_env",
                                types="str")

    workflow.add_execgroup(
        "config0-hub:::aws::codebuild_evntbrdg_sns_lambda", "tf_execgroup"
    )
    workflow.add_subworkflow('config0-hub:::config0_core::tf_executor')

    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    tf = TFConstructor(workflow=workflow,
                       provider="aws",
                       execgroup_name=workflow.tf_execgroup.name,
                       resource_name=workflow.topic_name,
                       resource_type="sns_topic_subscription")

    tf.include(values={
        "aws_default_region": workflow.aws_default_region,
        "topic_name": workflow.topic_name,
    })

    tf.output(keys=["sns_topic_arn", "cloudwatch_arn", "endpoint"])

    workflow.tf_executor.insert(display=True, **tf.get())

    return workflow.get_results()
