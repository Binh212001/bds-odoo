/** @odoo-module */

import { registry } from "@web/core/registry"
import { ChartRendererContact } from "@vitech_bds_contact/chart_renderer/chart_renderer"
import { TableRendererContact } from "@vitech_bds_contact/table_renderer/table_renderer"
import { TotalContact } from "@vitech_bds_contact/total_contact/total_contact"
import { loadJS } from "@web/core/assets"
const { Component, onWillStart, useRef, onMounted, useState } = owl

export class VitechBdsContactDashboard extends Component{
    setup(){

    }
}

VitechBdsContactDashboard.template = "vitech.VitechBdsContactDashboard"
VitechBdsContactDashboard.components = { ChartRendererContact, TableRendererContact, TotalContact }

registry.category("actions").add("vitech.bds_contact_dashboard", VitechBdsContactDashboard)