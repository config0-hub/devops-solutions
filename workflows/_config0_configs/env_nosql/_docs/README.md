# AWS network, MongoDB and EKS

`env_nosql` calls `network`, then `mongodb_eks`. The second workflow creates
an EKS cluster and an EC2 MongoDB replica set in parallel. The regional SSM
executor configures the MongoDB hosts.

The NAT instance job needs `vpc_id`, `public_subnet_ids` and
`private_route_table_id` when it runs. The MongoDB members and EKS nodes use
`private_subnet_ids`.

A chosen MongoDB admin login belongs in an input-variable set, not in `config0.yaml`: reference the set under this workflow's `inputvars:` and name its keys in `mongodb_username_key` and `mongodb_password_key`.

## Variables

### Required Variables

| Name | Description | Default |
|------|-------------|---------|
| env_name | Prefix for the VPC, EKS and MongoDB names | &nbsp; |
| vpc_id | VPC network identifier | &nbsp; |
| ssh_key_name | EC2 key pair name for the MongoDB instances | &nbsp; |
| instance_profile_name | IAM instance profile granting SSM access | &nbsp; |
| managed_tag_key | Tag key the SSM executor matches on | &nbsp; |
| managed_tag_value | Tag value the SSM executor matches on | &nbsp; |
| install_name | Name of the `ssm_ec2_exec_eventbridge_install` record the host orders run through | &nbsp; |
| db_sg_id | Database security group ID | `null` |

### Optional Variables

| Name | Description | Default |
|------|-------------|---------|
| aws_default_region | Default AWS region | `eu-west-1` |
| cloud_tags_hash | Optional resource tags for the cloud provider. | `null` |
| public_subnet_ids | Subnet IDs required by the NAT instance job and `aws_eks_cluster` | `null` |
| private_route_table_id | Private route table ID | `null` |
| private_subnet_ids | Private subnet IDs | `null` |
| netvars_set_labels_hash | Labels in base64 that are inserted by the network variable set | `null` |
| netvars_set_arguments_hash | Arguments in base64 that are inserted by the network variable set | `null` |
| nat_instance_types | NAT instance compute types | `t3.nano,t3a.nano` |
| eks_cluster | EKS cluster name | `<env_name>-eks` |
| eks_cluster_version | Kubernetes version for EKS | `1.37` |
| eks_cluster_sg_id | Security group ID required when the aws_eks cluster job runs | `null` |
| eks_node_role_arn | IAM role ARN for EKS nodes | `null` |
| eks_node_max_capacity | Maximum EKS node count | `1` |
| eks_node_min_capacity | Minimum EKS node count | `1` |
| eks_node_desired_capacity | Desired EKS node count | `1` |
| eks_node_disksize | Disk size for EKS nodes (GiB) | `25` |
| eks_node_instance_types | EC2 instance types for EKS nodes | `["t3.medium","t3.large"]` |
| eks_node_ami_type | AMI type for EKS nodes | `AL2023_x86_64_STANDARD` |
| mongodb_num_of_replicas | MongoDB replica count | `3` |
| mongodb_ami | MongoDB node AMI ID | `null` |
| mongodb_ami_filter | MongoDB AMI filter criteria | `null` |
| mongodb_ami_owner | MongoDB AMI owner ID | `null` |
| mongodb_username | MongoDB admin username | `null` |
| mongodb_password | MongoDB admin password | `null` |
| mongodb_username_key | Key of the run_definition's input-variable set that holds the admin username; replaces `mongodb_username` | `null` |
| mongodb_password_key | Key of the run_definition's input-variable set that holds the admin password; replaces `mongodb_password` | `null` |
| mongodb_instance_type | MongoDB compute instance type | `t3.micro` |
| mongodb_disksize | MongoDB node disk size (GiB) | `20` |
| mongodb_volume_size | MongoDB data volume size (GiB) | `100` |
| mongodb_cluster | MongoDB cluster name | `<env_name>-mongodb` |

## Dependencies

### Subworkflows
- [config0-hub:::devops-solutions::network](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/network)
- [config0-hub:::devops-solutions::mongodb_eks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/mongodb_eks)

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>
