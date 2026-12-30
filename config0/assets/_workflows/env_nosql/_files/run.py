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

def run(wf):
    wf.run_timeout = 4500

    # general
    aws_default_region = wf.optional("aws_default_region", default="eu-west-1", types="str")
    env_name = wf.required("env_name", types="str")
    cloud_tags_hash = wf.optional("cloud_tags_hash", default="null", types="str")
    public_subnet_ids = wf.optional("public_subnet_ids", default="null", types="str")
    private_route_table_id = wf.optional("private_route_table_id", default="null", types="str")
    private_subnet_ids = wf.optional("private_subnet_ids", default="null", types="str")
    vpc_id = wf.required("vpc_id", types="str")

    # variable set
    netvars_set_labels_hash = wf.optional("netvars_set_labels_hash", default='null', types="str")
    netvars_set_arguments_hash = wf.optional("netvars_set_arguments_hash", default='null', types="str")
    nat_instance_types = wf.optional("nat_instance_types", types="str", default="t3.nano,t3a.nano")

    # eks
    wf.optional("eks_cluster", default="null", types="str")
    eks_cluster_version = wf.optional("eks_cluster_version", types="str", default="1.37")
    eks_cluster_sg_id = wf.optional("eks_cluster_sg_id", default="null", types="str")
    eks_node_role_arn = wf.optional("eks_node_role_arn", default="null", types="str")
    eks_node_max_capacity = wf.optional("eks_node_max_capacity", default=1, types="int")
    eks_node_min_capacity = wf.optional("eks_node_min_capacity", default=1, types="int")
    eks_node_desired_capacity = wf.optional("eks_node_desired_capacity", default=1, types="int")
    eks_node_disksize = wf.optional("eks_node_disksize", default=25, types="int")
    eks_node_instance_types = wf.optional("eks_node_instance_types",
                                          default=["t3.medium", "t3.large"],
                                          types="list")
    eks_node_ami_type = wf.optional("eks_node_ami_type", default="AL2023_x86_64_STANDARD", types="str")

    # mongodb
    ssh_key_name = wf.required("ssh_key_name", types="str")
    instance_profile_name = wf.required("instance_profile_name", types="str")
    managed_tag_key = wf.required("managed_tag_key", types="str")
    managed_tag_value = wf.required("managed_tag_value", types="str")

    # selects the ssm_ec2_exec_eventbridge install the host orders run through
    install_name = wf.required("install_name", types="str")
    mongodb_num_of_replicas = wf.required("mongodb_num_of_replicas", types="int", default="3")
    mongodb_ami = wf.optional("mongodb_ami", types="str", default="null")
    mongodb_ami_filter = wf.optional("mongodb_ami_filter", types="str", default="null")
    mongodb_ami_owner = wf.optional("mongodb_ami_owner", default="null")
    mongodb_username = wf.optional("mongodb_username", types="str", default="null")
    mongodb_password = wf.optional("mongodb_password", types="str", default="null")

    # each names a key of the run_definition's input variables that holds the login;
    # only the names travel, mongodb_replica_ubuntu reads the values
    mongodb_username_key = wf.optional("mongodb_username_key", types="str", default=None)
    mongodb_password_key = wf.optional("mongodb_password_key", types="str", default=None)
    db_sg_id = wf.required("db_sg_id", default="null")
    mongodb_instance_type = wf.optional("mongodb_instance_type", types="str", default="t3.micro")
    mongodb_disksize = wf.optional("mongodb_disksize", types="int", default="20")
    mongodb_volume_size = wf.optional("mongodb_volume_size", types="int", default=100)
    wf.optional("mongodb_cluster", types="str", default="null")

    # add subworkflow
    wf.add_subworkflow("config0-hub:::devops-solutions::network")
    wf.add_subworkflow("config0-hub:::devops-solutions::mongodb_eks")

    wf.unset_parallel()

    # eks
    if not wf.get_attr("eks_cluster"):
        wf.vars.eks_cluster = f'{env_name}-eks'

    # configure network
    arguments = {
        "env_name": env_name,
        "eks_cluster": wf.vars.eks_cluster,
        "cloud_tags_hash": cloud_tags_hash,
        "aws_default_region": aws_default_region,
        "vars_set_labels_hash": netvars_set_labels_hash,
        "vars_set_arguments_hash": netvars_set_arguments_hash,
        "vpc_id": vpc_id,
        "public_subnet_ids": public_subnet_ids,
        "private_route_table_id": private_route_table_id,
        "nat_instance_types": nat_instance_types
    }

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create 3tier env {wf.vars.eks_cluster}'
    }

    wf.workflows.network.insert(display=True, **inputargs)

    # configure db & eks
    if not wf.get_attr("mongodb_cluster"):
        wf.vars.mongodb_cluster = f'{env_name}-mongodb'

    arguments = {
        "env_name": env_name,
        "aws_default_region": aws_default_region,
        "mongodb_cluster": wf.vars.mongodb_cluster,
        "vpc_id": vpc_id,
        "cloud_tags_hash": cloud_tags_hash,
        "mongodb_num_of_replicas": mongodb_num_of_replicas,
        "mongodb_ami": mongodb_ami,
        "mongodb_ami_filter": mongodb_ami_filter,
        "mongodb_ami_owner": mongodb_ami_owner,
        "ssh_key_name": ssh_key_name,
        "instance_profile_name": instance_profile_name,
        "managed_tag_key": managed_tag_key,
        "managed_tag_value": managed_tag_value,
        "install_name": install_name,
        "db_sg_id": db_sg_id,
        "mongodb_instance_type": mongodb_instance_type,
        "mongodb_disksize": mongodb_disksize,
        "mongodb_volume_size": mongodb_volume_size,
        "public_subnet_ids": public_subnet_ids,
        "private_subnet_ids": private_subnet_ids,
        "eks_cluster_version": eks_cluster_version,
        "eks_node_role_arn": eks_node_role_arn,
        "eks_node_max_capacity": eks_node_max_capacity,
        "eks_node_min_capacity": eks_node_min_capacity,
        "eks_node_desired_capacity": eks_node_desired_capacity,
        "eks_node_disksize": eks_node_disksize,
        "eks_node_instance_types": eks_node_instance_types,
        "eks_node_ami_type": eks_node_ami_type,
        "eks_cluster": wf.vars.eks_cluster
    }

    if wf.get_attr("eks_cluster_sg_id"):
        arguments["eks_cluster_sg_id"] = eks_cluster_sg_id

    # A key argument names the login in the run_definition's input variables;
    # when it is set, its plain login does not travel in the order.
    if wf.get_attr("mongodb_username_key"):
        arguments["mongodb_username_key"] = mongodb_username_key
    elif wf.get_attr("mongodb_username"):
        arguments["mongodb_username"] = mongodb_username

    if wf.get_attr("mongodb_password_key"):
        arguments["mongodb_password_key"] = mongodb_password_key
    elif wf.get_attr("mongodb_password"):
        arguments["mongodb_password"] = mongodb_password

    inputargs = {
        "arguments": arguments,
        "automation_phase": "infrastructure",
        "human_description": f'create mongodb/eks cluster "{wf.vars.eks_cluster}"'
    }

    wf.workflows.mongodb_eks.insert(display=True, **inputargs)
