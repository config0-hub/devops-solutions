# 3-Tier NoSQL Environment with MongoDB and EKS

## Description
This stack creates a complete three-tier environment in AWS, including networking infrastructure, an EKS cluster for application hosting, and a MongoDB replicaset for the database. It sets up networking, deploys a MongoDB cluster with the specified number of replica nodes, and creates an EKS Kubernetes cluster with configured node groups.
Server access goes through the regional SSM executor (ssm_ec2_exec_eventbridge_install); the legacy bastion host is intentionally not used.

A chosen MongoDB admin login belongs in an input-variable set, not in `config0.yaml`: reference the set under this stack's `inputvars:` and name its keys in `mongodb_username_key` and `mongodb_password_key`.

## Variables

### Required Variables

| Name | Description | Default |
|------|-------------|---------|
| env_name | Configuration for env name | &nbsp; |
| vpc_id | VPC network identifier | &nbsp; |
| ssh_key_name | EC2 key pair name for the MongoDB instances | &nbsp; |
| instance_profile_name | IAM instance profile granting SSM access | &nbsp; |
| managed_tag_key | Tag key the SSM executor matches on | &nbsp; |
| managed_tag_value | Tag value the SSM executor matches on | &nbsp; |
| install_name | Name of the `ssm_ec2_exec_eventbridge_install` record the host orders run through | &nbsp; |
| db_sg_id | Database security group ID | null |

### Optional Variables

| Name | Description | Default |
|------|-------------|---------|
| aws_default_region | Default AWS region | eu-west-1 |
| cloud_tags_hash | Resource tags for cloud provider | &nbsp; |
| public_subnet_ids | Public subnet IDs | null |
| private_route_table_id | Private route table ID | null |
| private_subnet_ids | Private subnet IDs | null |
| netvars_set_labels_hash | Labels in base64 that are inserted by the network variable set | null |
| netvars_set_arguments_hash | Arguments in base64 that are inserted by the network variable set | null |
| nat_instance_types | NAT instance compute types | t3.nano,t3a.nano |
| nat_cidr_ingress_accept | Allowed CIDR blocks for NAT | 0.0.0.0/0 |
| eks_cluster | EKS cluster name | null |
| eks_cluster_version | Kubernetes version for EKS | 1.37 |
| eks_cluster_sg_id | EKS cluster security group ID | null |
| eks_node_role_arn | IAM role ARN for EKS nodes | null |
| eks_node_max_capacity | Maximum EKS node count | 1 |
| eks_node_min_capacity | Minimum EKS node count | 1 |
| eks_node_desired_capacity | Desired EKS node count | 1 |
| eks_node_disksize | Disk size for EKS nodes (GB) | 25 |
| eks_node_instance_types | EC2 instance types for EKS nodes | ["t3.medium","t3.large"] |
| eks_node_ami_type | AMI type for EKS nodes | AL2023_x86_64_STANDARD |
| mongodb_num_of_replicas | MongoDB replica count | 3 |
| mongodb_ami | MongoDB node AMI ID | null |
| mongodb_ami_filter | MongoDB AMI filter criteria | null |
| mongodb_ami_owner | MongoDB AMI owner ID | null |
| mongodb_username | MongoDB admin username | null |
| mongodb_password | MongoDB admin password | null |
| mongodb_username_key | Key of the project's input-variable set that holds the admin username; replaces `mongodb_username` | null |
| mongodb_password_key | Key of the project's input-variable set that holds the admin password; replaces `mongodb_password` | null |
| mongodb_instance_type | MongoDB compute instance type | t3.micro |
| mongodb_disksize | MongoDB node disk size (GB) | 20 |
| mongodb_volume_size | MongoDB data volume size (GB) | 100 |
| mongodb_cluster | MongoDB cluster name | null |

## Dependencies

### Substacks
- [config0-hub:::devops-solutions::network](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/network)
- [config0-hub:::devops-solutions::mongodb_eks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/mongodb_eks)

### Execgroups
None

### Scripts
None

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>