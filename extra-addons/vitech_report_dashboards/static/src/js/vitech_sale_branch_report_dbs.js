/** @odoo-module */

import { registry } from "@web/core/registry"
import { TotalSaleGeneral } from "@vitech_report_dashboards/total_sales_general/total_sales_general"
import { TableSaleBranchGeneralRenderer } from "@vitech_report_dashboards/table_sale_branch_general_renderer/table_sale_branch_general_renderer"
import { TableUnitProjectBranchGeneralRenderer } from "@vitech_report_dashboards/table_unit_project_branch_general_renderer/table_unit_project_branch_general_renderer"
import { loadJS, loadCSS} from "@web/core/assets"
const { Component, onWillStart, useRef, onMounted, useState } = owl

export class VitechSaleBranchReportDbs extends Component{
    setup(){
        this.datepickerrange =useRef('datepickerrange')
        this.state = useState({
            dateRange:{
                fromDate:"",
                toDate:""}
        })
        onWillStart(async ()=>{
            await loadJS("https://cdn.jsdelivr.net/momentjs/latest/moment.min.js")
            await loadJS("https://cdn.jsdelivr.net/npm/daterangepicker/daterangepicker.min.js")
            await loadCSS("https://cdn.jsdelivr.net/npm/daterangepicker/daterangepicker.css")
        })
        onMounted(()=>this.loadDatePicker())
    }

    loadDatePicker() {
        $(this.datepickerrange.el).daterangepicker()
        $(this.datepickerrange.el).on('apply.daterangepicker',(ev, picker) =>{
            this.state.dateRange.fromDate = picker.startDate.format('MM/DD/YYYY');
            this.state.dateRange.toDate = picker.endDate.format('MM/DD/YYYY');
            this.callChildMethod()
//            this.onClickChange()
         })
//        $(this.todatepickdata.el).daterangepicker()
    }

    callChildMethod() {

        this.env.bus.trigger('call-child-method-total-sale_branch',this.state.dateRange);
        this.env.bus.trigger('call-child-method-table-sale_branch',this.state.dateRange);
    }
}

VitechSaleBranchReportDbs.template = "vitech.VitechSaleBranchReportDbs"
VitechSaleBranchReportDbs.components = { TableSaleBranchGeneralRenderer, TotalSaleGeneral, TableUnitProjectBranchGeneralRenderer }

registry.category("actions").add("vitech.sale_branch_report_dbs", VitechSaleBranchReportDbs)