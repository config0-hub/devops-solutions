resource "aws_sfn_state_machine" "sfn_state_machine" {
  name     = "${var.ci_environment}-${var.step_function_name}"
  role_arn = aws_iam_role.default.arn
  tags     = var.cloud_tags

  definition = jsonencode({
    Comment = "The state machine processes webhook from code repo, executes codebuild, and checks results"
    StartAt = "ProcessWebhook"
    States = {
      ProcessWebhook = {
        Type     = "Task"
        Resource = "arn:aws:lambda:${var.aws_default_region}:${data.aws_caller_identity.current.account_id}:function:${var.ci_environment}-${var.process_webhook}"
        Next     = "ChkProcessWebhook"
      }
      ChkProcessWebhook = {
        Type = "Choice"
        Choices = [
          {
            Variable      = "$.continue"
            BooleanEquals = true
            Next          = "PkgCodeToS3"
          }
        ]
        Default = "Done"
      }
      PkgCodeToS3 = {
        Type      = "Task"
        Resource  = "arn:aws:lambda:${var.aws_default_region}:${data.aws_caller_identity.current.account_id}:function:${var.ci_environment}-${var.pkgcode_to_s3}"
        Next      = "ChkPkgCodeToS3"
        InputPath = "$.body"
      }
      ChkPkgCodeToS3 = {
        Type = "Choice"
        Choices = [
          {
            Variable      = "$.continue"
            BooleanEquals = true
            Next          = "TriggerCodebuild"
          }
        ]
        Default = "Done"
      }
      TriggerCodebuild = {
        Type      = "Task"
        Resource  = "arn:aws:lambda:${var.aws_default_region}:${data.aws_caller_identity.current.account_id}:function:${var.ci_environment}-${var.trigger_codebuild}"
        Next      = "ChkTriggerCodebuild"
        InputPath = "$.body"
      }
      ChkTriggerCodebuild = {
        Type = "Choice"
        Choices = [
          {
            Variable      = "$.continue"
            BooleanEquals = true
            Next          = "WaitCodebuildCheck"
          }
        ]
        Default = "Done"
      }
      WaitCodebuildCheck = {
        Type    = "Wait"
        Seconds = 30
        Next    = "CheckCodebuild"
        Comment = "Wait to Check CodeBuild completion"
      }

      # SNS delivers completion to check-codebuild. Watch its result instead
      # of invoking the same Lambda again 30 seconds after each start.
      CheckCodebuild = {
        Type     = "Task"
        Resource = "arn:aws:states:::dynamodb:getItem"
        Parameters = {
          TableName            = "ci-shared-runs"
          Key                  = { _id = { "S.$" = "$.run_id" } }
          ProjectionExpression = "build_status"
          ConsistentRead       = true
        }
        ResultPath = "$.run"
        Next       = "ChkCheckCodebuild"
      }
      ChkCheckCodebuild = {
        Type = "Choice"
        Choices = [
          {
            And = [
              { Variable = "$.run.Item.build_status.S", IsPresent = true },
              { Variable = "$.run.Item.build_status.S", StringEquals = "successful" }
            ]
            Next = "Done"
          },
          { Variable = "$.run.Item.build_status.S", IsPresent = true, Next = "BuildFailed" },
          {
            Variable                       = "$$.State.EnteredTime"
            TimestampGreaterThanEqualsPath = "$.build_deadline"
            Next                           = "CheckAtDeadline"
          }
        ]
        Default = "WaitCodebuildCheck"
      }

      # EventBridge delivery is best effort. Keep the check at the existing
      # build deadline if the terminal event never closed the run.
      CheckAtDeadline = {
        Type       = "Task"
        Resource   = "arn:aws:lambda:${var.aws_default_region}:${data.aws_caller_identity.current.account_id}:function:${var.ci_environment}-${var.check_codebuild}"
        Parameters = { "build_id.$" = "$.build_id" }
        Next       = "CheckDeadlineResult"
      }
      CheckDeadlineResult = {
        Type = "Choice"
        Choices = [
          { Variable = "$.status", StringEquals = "successful", Next = "Done" }
        ]
        Default = "BuildFailed"
      }
      BuildFailed = {
        Type  = "Fail"
        Error = "CodeBuildFailed"
      }
      Done = {
        Type = "Pass"
        End  = true
      }
    }
  })
}
