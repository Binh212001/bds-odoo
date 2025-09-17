/** @odoo-module */

import {registry} from "@web/core/registry";
import {listView} from "@web/views/list/list_view";
import {VitechRealEstateProjectMobile} from "./vitech_project_mobile";

const listViewUnit = {
   ...listView,
   Renderer: VitechRealEstateProjectMobile,
}

registry.category("views").add("list_for_unit", listViewUnit);
