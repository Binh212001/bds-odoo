/** @odoo-module */

import {registry} from "@web/core/registry";
import {listView} from "@web/views/list/list_view";
import {ListRendererForProject} from "./list_renderer";



const listViewProject = {
   ...listView,
   Renderer: ListRendererForProject,
}

registry.category("views").add("list_for_project", listViewProject);
