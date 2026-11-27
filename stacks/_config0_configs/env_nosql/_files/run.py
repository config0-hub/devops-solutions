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

def run(stackargs):

    # instantiate authoring stack
    stack = newStack(stackargs)

    # general
    stack.parse.add_optional(key="aws_default_region",
                             default="eu-west-1",
                             types="str")

    stack.parse.add_required(key="env_name",
                             types="str")

    stack.parse.add_optional(key="cloud_tags_hash",
                             types="str")

    stack.parse.add_optional(key="public_subnet_ids",
                             default="null",
                             types="str")

    stack.parse.add_optional(key="private_route_table_id",
                             default="null",
                             types="str")

    stack.parse.add_optional(key="private_subnet_ids",
                             default="null",
                             types="str")

    stack.parse.add_required(key="vpc_id",
                             types="str")

    # variable set
    stack.parse.add_optional(key="netvars_set_labels_hash",
                             default='null',
                             types="str")

    stack.parse.add_optional(key="netvars_set_arguments_hash",
                             default='null',
                             types="str")

    stack.parse.add_optional(key="nat_instance_types",
                             types="str",
                             default="t3.nano,t3a.nano")

    stack.parse.add_optional(key="nat_cidr_ingress_accept",
                             types="str",
                             default="0.0.0.0/0")

    # eks
    stack.parse.add_optional(key="eks_cluster",
                             default="null",
                             types="str")

    stack.parse.add_optional(key="eks_cluster_version",
                             types="str",
                             default="1.37")

    stack.parse.add_optional(key="eks_cluster_sg_id",
                             default="null",
                             types="str")

    stack.parse.add_optional(key="eks_node_role_arn",
                             default="null",
                             types="str")

    stack.parse.add_optional(key="eks_node_max_capacity",
                             default=1,
                             types="int")

    stack.parse.add_optional(key="eks_node_min_capacity",
                             default=1,
                             types="int")

    stack.parse.add_optional(key="eks_node_desired_capacity",
                             default=1,
                             types="int")

    stack.parse.add_optional(key="eks_node_disksize",
                             default=25,
                             types="int")

    stack.parse.add_optional(key="eks_node_instance_types",
                             default=["t3.medium", "t3.large"],
                             types="list")

    stack.parse.add_optional(key="eks_node_ami_type",
                             default="AL2023_x86_64_STANDARD",
                             types="str")

    # mongodb
    stack.parse.add_required(key="ssh_key_name",
                             types="str")

    stack.parse.add_required(key="instance_profile_name",
                             types="str")

    stack.parse.add_required(key="managed_tag_key",
                             types="str")

    stack.parse.add_required(key="managed_tag_value",
                             types="str")

    # selects the ssm_ec2_exec_eventbridge install the host orders run through
    stack.parse.add_required(key="install_name",
                             types="str")

    stack.parse.add_required(key="mongodb_num_of_replicas",
                             types="int",
                             default="3")

    stack.parse.add_optional(key="mongodb_ami",
                             types="str",
                             default="null")

    stack.parse.add_optional(key="mongodb_ami_filter",
                             types="str",
                             default="null")

    stack.parse.add_optional(key="mongodb_ami_owner",
                             default="null")

    stack.parse.add_optional(key="mongodb_username",
                             types="str",
                             default="null")

    stack.parse.add_optional(key="mongodb_password",
                             types="str",
                             default="null")

    # each names a key of the project's input variables that holds the login;
    # only the names travel, mongodb_replica_ubuntu reads the values
    stack.parse.add_optional(key="mongodb_username_key",
                             types="str",
                             default=None)

    stack.parse.add_optional(key="mongodb_password_key",
                             types="str",
                             default=None)

    stack.parse.add_required(key="db_sg_id",
                             default="null")

    stack.parse.add_optional(key="mongodb_instance_type",
                             types="str",
                             default="t3.micro")

    stack.parse.add_optional(key="mongodb_disksize",
                             types="int",
                             default="20")

    stack.parse.add_optional(key="mongodb_volume_size",
                             types="int",
                             default=100)

    stack.parse.add_optional(key="mongodb_cluster",
                             types="str",
                             default="null")

    # add substack
    stack.add_substack("config0-hub:::devops-solutions::network")
    stack.add_substack("config0-hub:::devops-solutions::mongodb_eks")

    # initialize
    stack.init_variables()
    stack.init_substacks()
    stack.unset_parallel()

    # eks
    if not stack.get_attr("eks_cluster"):
        stack.set_variable("eks_cluster",
                           f'{stack.env_name}-eks')

    # configure network
    arguments = {
        "env_name": stack.env_name,
        "cloud_tags_hash": stack.cloud_tags_hash,
        "aws_default_region": stack.aws_default_region,
        "vars_set_labels_hash": stack.netvars_set_labels_hash,
        "vars_set_arguments_hash": stack.netvars_set_arguments_hash,
        "vpc_id": stack.vpc_id,
        "public_subnet_ids": stack.public_subnet_ids,
        "private_route_table_id": stack.private_route_table_id,
        "nat_instance_types": stack.nat_instance_types,
        "nat_cidr_ingress_accept": stack.nat_cidr_ingress_accept
    }

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create 3tier env {stack.eks_cluster}'
    }

    stack.network.insert(display=True,
                         **inputargs)

    # configure db & eks
    if not stack.get_attr("mongodb_cluster"):
        stack.set_variable("mongodb_cluster",
                           f'{stack.env_name}-mongodb')

    arguments = {
        "env_name": stack.env_name,
        "aws_default_region": stack.aws_default_region,
        "mongodb_cluster": stack.mongodb_cluster,
        "vpc_id": stack.vpc_id,
        "cloud_tags_hash": stack.cloud_tags_hash,
        "mongodb_num_of_replicas": stack.mongodb_num_of_replicas,
        "mongodb_ami": stack.mongodb_ami,
        "mongodb_ami_filter": stack.mongodb_ami_filter,
        "mongodb_ami_owner": stack.mongodb_ami_owner,
        "ssh_key_name": stack.ssh_key_name,
        "instance_profile_name": stack.instance_profile_name,
        "managed_tag_key": stack.managed_tag_key,
        "managed_tag_value": stack.managed_tag_value,
        "install_name": stack.install_name,
        "db_sg_id": stack.db_sg_id,
        "mongodb_instance_type": stack.mongodb_instance_type,
        "mongodb_disksize": stack.mongodb_disksize,
        "mongodb_volume_size": stack.mongodb_volume_size,
        "public_subnet_ids": stack.public_subnet_ids,
        "private_subnet_ids": stack.private_subnet_ids,
        "eks_cluster_version": stack.eks_cluster_version,
        "eks_node_role_arn": stack.eks_node_role_arn,
        "eks_node_max_capacity": stack.eks_node_max_capacity,
        "eks_node_min_capacity": stack.eks_node_min_capacity,
        "eks_node_desired_capacity": stack.eks_node_desired_capacity,
        "eks_node_disksize": stack.eks_node_disksize,
        "eks_node_instance_types": stack.eks_node_instance_types,
        "eks_node_ami_type": stack.eks_node_ami_type,
        "eks_cluster": stack.eks_cluster
    }

    if stack.get_attr("eks_cluster_sg_id"):
        arguments["eks_cluster_sg_id"] = stack.eks_cluster_sg_id

    # A key argument names the login in the project's input variables;
    # when it is set, its plain login does not travel in the order.
    if stack.get_attr("mongodb_username_key"):
        arguments["mongodb_username_key"] = stack.mongodb_username_key
    elif stack.get_attr("mongodb_username"):
        arguments["mongodb_username"] = stack.mongodb_username

    if stack.get_attr("mongodb_password_key"):
        arguments["mongodb_password_key"] = stack.mongodb_password_key
    elif stack.get_attr("mongodb_password"):
        arguments["mongodb_password"] = stack.mongodb_password

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create mongodb/eks cluster "{stack.eks_cluster}"'
    }

    stack.mongodb_eks.insert(display=True,
                             **inputargs)

    return stack.get_results()
