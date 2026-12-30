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

class Main(newSchedWorkflow):

    def __init__(self, workflowargs):
        newSchedWorkflow.__init__(self, workflowargs)
        wf = self.wf
        # add subworkflow
        wf.add_subworkflow("config0-hub:::aws_networking::aws_vpc_simple")
        wf.add_subworkflow("config0-hub:::config0_core::network_vars_set")
        wf.add_subworkflow("config0-hub:::aws_networking::aws_nat_inst_vpc")

    def _declare_common_inputs(self):
        wf = self.wf
        wf.optional("aws_default_region", default="eu-west-1", types="str")
        wf.optional("cloud_tags_hash", types="str")
        wf.optional("vars_set_arguments_hash", default=None, types="str")
        wf.optional("vars_set_labels_hash", types="str")
        wf.required("env_name", types="str")
        wf.optional("eks_cluster", default="null", types="str")

        # nat instance vars
        wf.optional("vpc_id", default="null", types="str")
        wf.optional("public_subnet_ids", types="str")
        wf.optional("private_route_table_id", types="str")

        # sensible defaults
        wf.optional("nat_instance_types", types="str", default="t3.nano,t3a.nano")

    def _get_vpc_name(self):
        wf = self.wf
        return f'{wf.vars.env_name}-vpc'

    def _get_default_eks_cluster_name(self):
        wf = self.wf
        return f'{wf.vars.env_name}-eks'

    def _get_vars_set(self):
        wf = self.wf
        return f'{wf.vars.env_name}-network_vars_set'

    def _set_cloud_tag_hash(self):
        wf = self.wf
        # cloud_tags_hash is optional: unset means no caller tags.
        if wf.get_attr("cloud_tags_hash"):
            cloud_tags = wf.deserialize(wf.vars.cloud_tags_hash, json=True)
        else:
            cloud_tags = {}

        cloud_tags.update({
            "env_name": wf.vars.env_name,
            "aws_default_region": wf.vars.aws_default_region
        })

        return wf.serialize(cloud_tags, json=False)

    def run_vpc(self):
        wf = self.wf
        self._declare_common_inputs()
        wf.verify_variables()

        if wf.get_attr("eks_cluster"):
            eks_cluster = wf.vars.eks_cluster
        else:
            eks_cluster = self._get_default_eks_cluster_name()  # default

        vpc_name = self._get_vpc_name()
        arguments = {
            "vpc_name": vpc_name,
            "eks_cluster": eks_cluster,
            "publish_to_saas": True,
            "cloud_tags_hash": self._set_cloud_tag_hash(),
            "aws_default_region": wf.vars.aws_default_region
        }

        human_description = f'Create vpc "{vpc_name}"'

        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return wf.workflows.aws_vpc_simple.insert(display=True, **inputargs)

    def run_network_vars_set(self):
        wf = self.wf
        self._declare_common_inputs()
        wf.verify_variables()

        arguments = {
            "evaluate": False,
            "vars_set_name": self._get_vars_set()
        }

        if wf.vars.vars_set_arguments_hash:
            arguments["arguments_hash"] = wf.vars.vars_set_arguments_hash

        # Human decision 2026-09-12 (run williaumwu_gvrrsw, run_definition envsql-track):
        # "It doesn't mean that it's a necessary requirement, but we're going to
        # force it as a requirement. We're going to be very opinionated about
        # this because we don't want users making this mistake. It's very
        # detrimental if it can't find or query variable sets to actually
        # resolve into actual variables to be used in workflows."
        # network_vars_set now requires labels_hash. Always pass it: use the
        # fixture-supplied vars_set_labels_hash when present, otherwise reuse
        # this run's own cloud-tag source (the same one run_vpc and
        # run_nat_instance already stamp on their resources) rather than
        # invent a new label.
        if wf.get_attr("vars_set_labels_hash"):
            arguments["labels_hash"] = wf.vars.vars_set_labels_hash
        else:
            arguments["labels_hash"] = self._set_cloud_tag_hash()

        human_description = f'Create network_vars_set "{self._get_vars_set()}"'

        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return wf.workflows.network_vars_set.insert(display=True, **inputargs)

    def run_nat_instance(self):
        wf = self.wf
        self._declare_common_inputs()
        wf.verify_variables()

        for req_key in ["vpc_id", "public_subnet_ids", "private_route_table_id"]:
            if wf.get_attr(req_key):
                continue
            raise Exception(f'nat instance requires argument "{req_key}"')

        arguments = {
            "cloud_tags_hash": self._set_cloud_tag_hash(),
            "service_name": wf.vars.env_name,
            "instance_types": wf.vars.nat_instance_types,
            "public_subnet_ids": wf.vars.public_subnet_ids,
            "private_route_table_id": wf.vars.private_route_table_id,
            "vpc_id": wf.vars.vpc_id,
            "aws_default_region": wf.vars.aws_default_region
        }

        human_description = f'Create NAT instance "{wf.vars.env_name}"'

        inputargs = {
            "arguments": arguments,
            "automation_phase": "infrastructure",
            "human_description": human_description
        }

        return wf.workflows.aws_nat_inst_vpc.insert(display=True, **inputargs)

    def run(self):
        wf = self.wf
        wf.unset_parallel()
        self.add_job("vpc")
        self.add_job("network_vars_set")
        self.add_job("nat_instance")

        return self.finalize_jobs()

    def schedule(self):
        sched = self.new_schedule()
        sched.job = "vpc"
        sched.archive.run_timeout = 1800
        sched.archive.timewait = 120
        sched.human_description = "Creates vpc"
        sched.on_success = ["network_vars_set"]
        self.add_schedule()

        sched = self.new_schedule()
        sched.job = "network_vars_set"
        sched.archive.run_timeout = 900
        sched.archive.timewait = 120
        sched.human_description = "Creates variable set"
        sched.on_success = ["nat_instance"]
        self.add_schedule()

        sched = self.new_schedule()
        sched.job = "nat_instance"
        sched.archive.run_timeout = 1200
        sched.archive.timewait = 120
        sched.human_description = 'Create nat instance'
        self.add_schedule()

        return self.get_schedules()
