# 3-Tier Streaming Environment with Kafka and EKS

## Description
This stack creates a three-tier environment with Kafka and EKS clusters on AWS. It sets up the necessary networking components, security groups, and resources for a complete deployment.
Server access goes through the regional SSM executor (ssm_ec2_exec_eventbridge_install); the legacy bastion host is intentionally not used.

This stack is a Method Helper, so its one job gets the default 4800-second timeout. The network, EKS and the seven Kafka tiers are estimated at about 60 to 75 minutes. That is an estimate until a run measures it, and it is close to the 4800-second limit, so a `config0.yaml` that runs this stack sets a longer timeout on its stack entry:

```yaml
spec:
  schedule:
    archive:
      timeout: 7200
```

## Variables

### Required Variables
| Name | Description | Default |
|------|-------------|---------|
| env_name | Configuration for env name | &nbsp; |
| vpc_id | VPC network identifier | &nbsp; |
| ssh_key_name | EC2 key pair name for the Kafka instances | &nbsp; |
| instance_profile_name | IAM instance profile granting SSM access | &nbsp; |
| managed_tag_key | Tag key the SSM executor matches on | &nbsp; |
| managed_tag_value | Tag value the SSM executor matches on | &nbsp; |
| db_sg_id | Database security group ID | null |
| install_name | Name of the `ssm_ec2_exec_eventbridge_install` record the host orders run through | &nbsp; |
| kafka_num_of_zookeeper | ZooKeeper node count | 1 |
| kafka_num_of_broker | Kafka broker count | 1 |
| kafka_num_of_schema_registry | Schema registry node count | 1 |
| kafka_num_of_connect | Kafka Connect node count | 1 |
| kafka_num_of_rest | Kafka REST proxy count | 1 |
| kafka_num_of_ksql | KSQL server count | 1 |
| kafka_num_of_control_center | Control Center node count | 1 |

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
| kafka_ami | Kafka node AMI ID | null |
| kafka_cluster | Kafka cluster name; when unset, `<env_name>-kafka` | null |
| kafka_ami_filter | Kafka AMI filter criteria | null |
| kafka_ami_owner | Kafka AMI owner ID | null |
| kafka_instance_type | EC2 instance type for every Kafka node; when unset, the `kafka_on_ec2` default applies | null |
| kafka_disksize | Kafka node disk size (GB) | 20 |

## Dependencies

### Substacks
- [config0-hub:::devops-solutions::network](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/network)
- [config0-hub:::devops-solutions::kafka_eks](https://api-app.config0.com/web_api/v1.0/stacks/config0-hub/kafka_eks)

### Execgroups
None found in the provided code.

### Scripts
None found in the provided code.

## License
<pre>
Copyright (C) 2025 Gary Leong <gary@config0.com>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, version 3 of the License.
</pre>