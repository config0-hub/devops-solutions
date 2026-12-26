"""Create managed PostgreSQL in a Neon organization."""

import shlex

from config0_publisher.terraform import TFConstructor


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="neon_org_id", types="str", tags="tfvar,db")
    stack.parse.add_required(key="neon_project", types="str", tags="tfvar,db")
    stack.parse.add_required(key="neon_region_id", types="str", tags="tfvar")
    stack.parse.add_required(key="database_name", types="str", tags="tfvar,db")
    stack.parse.add_optional(key="postgres_version", types="int", tags="tfvar,db", default=17)
    stack.parse.add_optional(key="allowed_ips", types="list", tags="tfvar", default=[])
    stack.add_execgroup("config0-hub:::devops-solutions::neon-postgres", "tf_execgroup")
    stack.add_substack("config0-hub:::config0_core::tf_executor")
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()
    stack.verify_variables()

    stack.set_variable("timeout", 1200)
    credentials = {
        "NEON_API_KEY": shlex.quote(stack.inputvars["NEON_API_KEY"]),
    }
    tf = TFConstructor(stack=stack, provider="neon", execgroup_name=stack.tf_execgroup.name,
                       resource_name=stack.neon_project, resource_type="neon_project", ssm_obj=credentials)
    tf.output(keys=["neon_project_id", "branch_id", "database_name", "database_host"])
    stack.tf_executor.insert(display=True, **tf.get())
    return stack.get_results()
