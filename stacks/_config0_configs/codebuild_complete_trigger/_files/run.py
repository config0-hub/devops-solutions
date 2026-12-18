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


def run(stackargs):

    # instantiate authoring stack
    stack = newStack(stackargs)

    # Add default variables
    stack.parse.add_required(key="topic_name",
                             tags="tfvar",
                             types="str")

    stack.parse.add_required(key="lambda_name",
                             tags="tfvar",
                             types="str")

    stack.parse.add_optional(key="initiator",
                             tags="tfvar",
                             types="str")

    stack.parse.add_optional(key="aws_default_region",
                             default="us-east-1",
                             tags="tfvar,resource,db,tf_exec_env",
                             types="str")

    # Add execgroup
    stack.add_execgroup("config0-hub:::aws::codebuild_evntbrdg_sns_lambda",
                        "tf_execgroup")

    # Add substack
    stack.add_substack('config0-hub:::config0_core::tf_executor')

    # Initialize Variables in stack
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()

    tf = TFConstructor(stack=stack,
                       provider="aws",
                       execgroup_name=stack.tf_execgroup.name,
                       resource_name=stack.topic_name,
                       resource_type="sns_topic_subscription")

    tf.include(values={
        "aws_default_region": stack.aws_default_region,
        "topic_name": stack.topic_name,
    })

    # the codebuild_evntbrdg_sns_lambda execgroup's output names
    tf.output(keys=["sns_topic_arn",
                    "cloudwatch_arn",
                    "endpoint"])

    # finalize the tf_executor
    stack.tf_executor.insert(display=True,
                             **tf.get())

    return stack.get_results()
