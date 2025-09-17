/** @odoo-module */

import { registry } from "@web/core/registry"
import { TableSaleDirectorRenderer } from "@vitech_report_dashboards/table_sale_director_renderer/table_sale_director_renderer"
import { TotalSaleDirector } from "@vitech_report_dashboards/total_sales_director/total_sales_director"
import { loadJS, loadCSS} from "@web/core/assets"
const { Component, onWillStart, useRef, onMounted, useState } = owl

export class VitechSaleReportDbs extends Component{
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
//        console.log(this.state.dateRange)
        this.env.bus.trigger('call-child-method-total-sale-director',this.state.dateRange);
        this.env.bus.trigger('call-child-method-table-sale-director',this.state.dateRange);
    }
}

VitechSaleReportDbs.template = "vitech.VitechSaleReportDbs"
VitechSaleReportDbs.components = { TableSaleDirectorRenderer, TotalSaleDirector }

registry.category("actions").add("vitech.sale_report_dbs", VitechSaleReportDbs)