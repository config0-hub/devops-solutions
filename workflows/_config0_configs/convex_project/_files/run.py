"""Create a Convex project and its production deployment."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="convex_team_id", types="int", tags="tfvar,db")
    workflow.parse.add_required(key="convex_project_name", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="deployment_region", types="str", tags="tfvar")
    workflow.add_execgroup("config0-hub:::devops-solutions::convex-project", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()
    workflow.verify_variables()

    workflow.set_variable("timeout", 1200)
    credentials = {
        "CONVEX_ACCESS_TOKEN": shlex.quote(workflow.inputvars["CONVEX_ACCESS_TOKEN"]),
    }
    tf = TFConstructor(workflow=workflow, provider="convex", execgroup_name=workflow.tf_execgroup.name,
                       resource_name=workflow.convex_project_name, resource_type="convex_project", ssm_obj=credentials)
    tf.output(keys=["convex_project_id", "deployment_name", "deployment_url"])
    workflow.tf_executor.insert(display=True, **tf.get())
    return workflow.get_results()
