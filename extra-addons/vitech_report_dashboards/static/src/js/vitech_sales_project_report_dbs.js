/** @odoo-module */

import {registry} from "@web/core/registry"
import {ChartRendererSale} from "@vitech_report_dashboards/chart_renderer/chart_renderer"
import {TableRendererSale} from "@vitech_report_dashboards/table_renderer/table_renderer"
import {TotalSale} from "@vitech_report_dashboards/total_contact/total_contact"
import {loadJS, loadCSS} from "@web/core/assets"
import {OdooConvert} from "@vitech_real_estate_core/utils/odoo_date";

const {Component, onWillStart, useRef, onMounted, useState} = owl

export class VitechSaleProjectReportDbs extends Component {
    setup() {
        this.datepickerrange = useRef('datepickerrange')
        this.year = useRef('year_select')
        this.state = useState({
            dateRange: {
                fromDate: "",
                toDate: ""
            },
            year: new Date().getFullYear(),
        })
        onWillStart(async () => {
            await loadJS("https://cdn.jsdelivr.net/momentjs/latest/moment.min.js")
            await loadJS("https://cdn.jsdelivr.net/npm/daterangepicker/daterangepicker.min.js")
            await loadCSS("https://cdn.jsdelivr.net/npm/daterangepicker/daterangepicker.css")
        })
        onMounted(() => this.loadDatePicker())
    }

    loadDatePicker() {
        $(this.datepickerrange.el).daterangepicker()
        $(this.datepickerrange.el).on('apply.daterangepicker', (ev, picker) => {
            this.state.dateRange.fromDate = picker.startDate.format('MM/DD/YYYY')
            this.state.dateRange.toDate = picker.endDate.format('MM/DD/YYYY')
            this.callChildMethod()
            // this.onClickChange()
        })
        // $(this.todatepickdata.el).daterangepicker()
    }

    onYearChange() {
        this.state.year = new Date().getFullYear() - this.year.el.value
        const fromDate = `01/01/${this.state.year}`;
        const toDate = `12/31/${this.state.year}`;
        this.env.bus.trigger('call-child-method-chart', {
            year: this.state.year,
            fromDate,
            toDate
        });
    }

    callChildMethod() {
        this.env.bus.trigger('call-child-method-total', this.state.dateRange);
        this.env.bus.trigger('call-child-method-table', this.state.dateRange);
    }
}

VitechSaleProjectReportDbs.template = "vitech.VitechSaleProjectReportDbs"
VitechSaleProjectReportDbs.components = {ChartRendererSale, TableRendererSale, TotalSale}

registry.category("actions").add("vitech.sale_project_report_dbs", VitechSaleProjectReportDbs)
