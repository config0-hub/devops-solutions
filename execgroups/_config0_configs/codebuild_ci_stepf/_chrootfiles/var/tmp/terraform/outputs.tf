output "role_arn" {
  description = "ARN of the execution role that Step Functions assumes."
  value       = aws_sfn_state_machine.sfn_state_machine.role_arn
}

output "arn" {
  description = "ARN of the CI state machine to start for each webhook."
  value       = aws_sfn_state_machine.sfn_state_machine.arn
}
