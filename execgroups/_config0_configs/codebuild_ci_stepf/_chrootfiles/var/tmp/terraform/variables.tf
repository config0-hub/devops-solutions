variable "aws_default_region" {
  description = "AWS region for the state machine, Lambda functions and CI runs table."
  type        = string
  default     = "eu-west-1"
}

variable "ci_environment" {
  description = "Prefix for the state machine and Lambda function names."
  type        = string
}

variable "step_function_name" {
  description = "Base name for the state machine, IAM role and inline policy."
  type        = string
  default     = "apigw-codebuild-ci"
}

variable "process_webhook" {
  description = "Lambda name without the environment prefix for processing webhooks."
  type        = string
  default     = "process-webhook"
}

variable "pkgcode_to_s3" {
  description = "Lambda name without the environment prefix for uploading source archives to S3."
  type        = string
  default     = "pkgcode-to-s3"
}

variable "check_codebuild" {
  description = "Lambda name without the environment prefix for checking build status at the deadline."
  type        = string
  default     = "check-codebuild"
}

variable "trigger_codebuild" {
  description = "Lambda name without the environment prefix for starting CodeBuild builds."
  type        = string
  default     = "trigger-codebuild"
}

variable "cloud_tags" {
  description = "Tags for the state machine and its IAM role."
  type        = map(string)
  default     = {}
}
