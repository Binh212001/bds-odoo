/** @odoo-module */

import {registry} from "@web/core/registry"
import {ChartRenderer} from "../chart_renderer/chart_renderer"
import {TableRenderer} from "../table_renderer/table_renderer"
import {loadJS, loadCSS} from "@web/core/assets"

const {Component, onWillStart, useRef, onMounted, useState} = owl

export class VitechRealEstateDepositDashboard extends Component {

    setup() {
        this.fromdatepickdata = useRef("fromdatepicker")
        this.todatepickdata = useRef("todatepicker")
        this.state = useState({
            dateRange: {
                fromDate: "",
                toDate: ""
            }
        })

        onWillStart(async () => {
            await loadJS("https://cdn.jsdelivr.net/momentjs/latest/moment.min.js")
            await loadJS("https://cdn.jsdelivr.net/npm/daterangepicker/daterangepicker.min.js")
            await loadCSS("https://cdn.jsdelivr.net/npm/daterangepicker/daterangepicker.css")
        })

        onMounted(() => this.loadDatePicker())
    }

    loadDatePicker() {
        $(this.fromdatepickdata.el).daterangepicker()
        $(this.fromdatepickdata.el).on('apply.daterangepicker', (ev, picker) => {
            this.state.dateRange.fromDate = picker.startDate.format('MM/DD/YYYY');
            this.state.dateRange.toDate = picker.endDate.format('MM/DD/YYYY');
            this.callChildMethod()
//            this.onClickChange()
        })
//        $(this.todatepickdata.el).daterangepicker()
    }


    async onClickChangeFromDate() {
        this.state.dateRange.fromDate = this.fromdatepickdata.el.value.split(" - ")[0]
        this.state.dateRange.toDate = this.fromdatepickdata.el.value.split(" - ")[1]
        //        console.log(this.state.dateRange.fromDate)
        //        console.log(this.state.dateRange.toDate)
    }

    //    async onClickChangeToDate(){
    //        this.state.dateRange.toDate = this.todatepickdata.el.value
    //        console.log(this.state.dateRange.toDate)
    //    }
    async onClickChange() {
    //        this.onClickChangeFromDate()
    //        this.onClickChangeToDate()
    //        this.callChildMethod()
    }

    callChildMethod() {
        console.log(this.state.dateRange)
        this.env.bus.trigger('call-child-method', this.state.dateRange);
        this.env.bus.trigger('call-child-method-table', this.state.dateRange);
    }

}


VitechRealEstateDepositDashboard.template = "vitech.VitechRealEstateDepositDashboard"
VitechRealEstateDepositDashboard.components = {ChartRenderer, TableRenderer}

registry.category("actions").add("vitech.real_estate_deposit_dashboard", VitechRealEstateDepositDashboard)
