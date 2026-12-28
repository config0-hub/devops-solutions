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

def run(workflowargs):

    # instantiate authoring workflow
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 4500

    # general
    workflow.parse.add_optional(key="aws_default_region",
                                default="eu-west-1",
                                types="str")

    workflow.parse.add_required(key="env_name",
                                types="str")

    workflow.parse.add_optional(key="cloud_tags_hash",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="public_subnet_ids",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="private_route_table_id",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="private_subnet_ids",
                                default="null",
                                types="str")

    workflow.parse.add_required(key="vpc_id",
                                types="str")

    # variable set
    workflow.parse.add_optional(key="netvars_set_labels_hash",
                                default='null',
                                types="str")

    workflow.parse.add_optional(key="netvars_set_arguments_hash",
                                default='null',
                                types="str")

    workflow.parse.add_optional(key="nat_instance_types",
                                types="str",
                                default="t3.nano,t3a.nano")

    # eks
    workflow.parse.add_optional(key="eks_cluster",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="eks_cluster_version",
                                types="str",
                                default="1.37")

    workflow.parse.add_optional(key="eks_cluster_sg_id",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="eks_node_role_arn",
                                default="null",
                                types="str")

    workflow.parse.add_optional(key="eks_node_max_capacity",
                                default=1,
                                types="int")

    workflow.parse.add_optional(key="eks_node_min_capacity",
                                default=1,
                                types="int")

    workflow.parse.add_optional(key="eks_node_desired_capacity",
                                default=1,
                                types="int")

    workflow.parse.add_optional(key="eks_node_disksize",
                                default=25,
                                types="int")

    workflow.parse.add_optional(key="eks_node_instance_types",
                                default=["t3.medium", "t3.large"],
                                types="list")

    workflow.parse.add_optional(key="eks_node_ami_type",
                                default="AL2023_x86_64_STANDARD",
                                types="str")

    # mongodb
    workflow.parse.add_required(key="ssh_key_name",
                                types="str")

    workflow.parse.add_required(key="instance_profile_name",
                                types="str")

    workflow.parse.add_required(key="managed_tag_key",
                                types="str")

    workflow.parse.add_required(key="managed_tag_value",
                                types="str")

    # selects the ssm_ec2_exec_eventbridge install the host orders run through
    workflow.parse.add_required(key="install_name",
                                types="str")

    workflow.parse.add_required(key="mongodb_num_of_replicas",
                                types="int",
                                default="3")

    workflow.parse.add_optional(key="mongodb_ami",
                                types="str",
                                default="null")

    workflow.parse.add_optional(key="mongodb_ami_filter",
                                types="str",
                                default="null")

    workflow.parse.add_optional(key="mongodb_ami_owner",
                                default="null")

    workflow.parse.add_optional(key="mongodb_username",
                                types="str",
                                default="null")

    workflow.parse.add_optional(key="mongodb_password",
                                types="str",
                                default="null")

    # each names a key of the run_definition's input variables that holds the login;
    # only the names travel, mongodb_replica_ubuntu reads the values
    workflow.parse.add_optional(key="mongodb_username_key",
                                types="str",
                                default=None)

    workflow.parse.add_optional(key="mongodb_password_key",
                                types="str",
                                default=None)

    workflow.parse.add_required(key="db_sg_id",
                                default="null")

    workflow.parse.add_optional(key="mongodb_instance_type",
                                types="str",
                                default="t3.micro")

    workflow.parse.add_optional(key="mongodb_disksize",
                                types="int",
                                default="20")

    workflow.parse.add_optional(key="mongodb_volume_size",
                                types="int",
                                default=100)

    workflow.parse.add_optional(key="mongodb_cluster",
                                types="str",
                                default="null")

    # add subworkflow
    workflow.add_subworkflow("config0-hub:::devops-solutions::network")
    workflow.add_subworkflow("config0-hub:::devops-solutions::mongodb_eks")

    # initialize
    workflow.init_variables()
    workflow.init_subworkflows()
    workflow.unset_parallel()

    # eks
    if not workflow.get_attr("eks_cluster"):
        workflow.set_variable("eks_cluster",
                              f'{workflow.env_name}-eks')

    # configure network
    arguments = {
        "env_name": workflow.env_name,
        "eks_cluster": workflow.eks_cluster,
        "cloud_tags_hash": workflow.cloud_tags_hash,
        "aws_default_region": workflow.aws_default_region,
        "vars_set_labels_hash": workflow.netvars_set_labels_hash,
        "vars_set_arguments_hash": workflow.netvars_set_arguments_hash,
        "vpc_id": workflow.vpc_id,
        "public_subnet_ids": workflow.public_subnet_ids,
        "private_route_table_id": workflow.private_route_table_id,
        "nat_instance_types": workflow.nat_instance_types
    }

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create 3tier env {workflow.eks_cluster}'
    }

    workflow.network.insert(display=True,
                            **inputargs)

    # configure db & eks
    if not workflow.get_attr("mongodb_cluster"):
        workflow.set_variable("mongodb_cluster",
                              f'{workflow.env_name}-mongodb')

    arguments = {
        "env_name": workflow.env_name,
        "aws_default_region": workflow.aws_default_region,
        "mongodb_cluster": workflow.mongodb_cluster,
        "vpc_id": workflow.vpc_id,
        "cloud_tags_hash": workflow.cloud_tags_hash,
        "mongodb_num_of_replicas": workflow.mongodb_num_of_replicas,
        "mongodb_ami": workflow.mongodb_ami,
        "mongodb_ami_filter": workflow.mongodb_ami_filter,
        "mongodb_ami_owner": workflow.mongodb_ami_owner,
        "ssh_key_name": workflow.ssh_key_name,
        "instance_profile_name": workflow.instance_profile_name,
        "managed_tag_key": workflow.managed_tag_key,
        "managed_tag_value": workflow.managed_tag_value,
        "install_name": workflow.install_name,
        "db_sg_id": workflow.db_sg_id,
        "mongodb_instance_type": workflow.mongodb_instance_type,
        "mongodb_disksize": workflow.mongodb_disksize,
        "mongodb_volume_size": workflow.mongodb_volume_size,
        "public_subnet_ids": workflow.public_subnet_ids,
        "private_subnet_ids": workflow.private_subnet_ids,
        "eks_cluster_version": workflow.eks_cluster_version,
        "eks_node_role_arn": workflow.eks_node_role_arn,
        "eks_node_max_capacity": workflow.eks_node_max_capacity,
        "eks_node_min_capacity": workflow.eks_node_min_capacity,
        "eks_node_desired_capacity": workflow.eks_node_desired_capacity,
        "eks_node_disksize": workflow.eks_node_disksize,
        "eks_node_instance_types": workflow.eks_node_instance_types,
        "eks_node_ami_type": workflow.eks_node_ami_type,
        "eks_cluster": workflow.eks_cluster
    }

    if workflow.get_attr("eks_cluster_sg_id"):
        arguments["eks_cluster_sg_id"] = workflow.eks_cluster_sg_id

    # A key argument names the login in the run_definition's input variables;
    # when it is set, its plain login does not travel in the order.
    if workflow.get_attr("mongodb_username_key"):
        arguments["mongodb_username_key"] = workflow.mongodb_username_key
    elif workflow.get_attr("mongodb_username"):
        arguments["mongodb_username"] = workflow.mongodb_username

    if workflow.get_attr("mongodb_password_key"):
        arguments["mongodb_password_key"] = workflow.mongodb_password_key
    elif workflow.get_attr("mongodb_password"):
        arguments["mongodb_password"] = workflow.mongodb_password

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create mongodb/eks cluster "{workflow.eks_cluster}"'
    }

    workflow.mongodb_eks.insert(display=True,
                                **inputargs)

    return workflow.get_results()
