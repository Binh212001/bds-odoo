/** @odoo-module */

import {loadJS} from "@web/core/assets"
import {useBus, useService} from "@web/core/utils/hooks";
import {OdooConvert} from "@vitech_real_estate_core/utils/odoo_date";
import {EventBus} from "@odoo/owl";

const {Component, useState, onWillStart, useRef, onMounted} = owl

export class ChartRenderer extends Component {
    constructor() {
        super(...arguments);
    }

    setup() {
        this.bus = new EventBus();
        useBus(this.env.bus, 'call-child-method', this.doSomething);
        this.chart = null
        this.chartRef = useRef("chart")
        this.fromdatepicker = useRef("fromdatepicker")
        this.todatepicker = useRef("todatepicker")
        onWillStart(async () => {
            await loadJS("https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js")
        })
        this.state = useState({
            data: {
                project_id: "",
                project_name: "",
                date: "",
                approved_count: "",
                pending_count: "",
                rejected_count: ""
            },
            dataList: [],
            totalDataCol: [],
            mindata: 0,
            maxdata: 0,
        })
        this.orm = useService("orm")
        this.model = "vitech.real.estate.deposit.statistics"
        this.searchInput = useRef("todatepicker")

        onWillStart(async () => {
            await this.getAllData()
        })
        onMounted(() => this.renderChart())
    }

    doSomething(data) {
        this.getAllDataSearch(data)
    }

    willUnmount() {
        this.env.bus.off('call-child-method', this);
    }

    async getAllData() {
        this.state.dataList = await this.orm.searchRead(
            this.model,
            [],
            ["project_id", "project_name", "date", "approved_count", "pending_count", "rejected_count"]
        );
        const totals = {approved: 0, pending: 0, rejected: 0};
        this.state.dataList.forEach(data => {
            totals.approved += data.approved_count || 0;
            totals.pending += data.pending_count || 0;
            totals.rejected += data.rejected_count || 0;
        });
        this.state.totalDataCol = [totals.approved, totals.pending, totals.rejected];
        const totalSum = totals.approved + totals.pending + totals.rejected;
        this.state.maxdata = Math.max(totalSum, 5);
    }


    async getAllDataSearch(dateRange) {
        this.state.dataList = await this.orm.searchRead(
            this.model,
            [
                ['date', '>=', OdooConvert.convertToOdooDateFormat(dateRange.detail.fromDate)],
                ['date', '<=', OdooConvert.convertToOdooDateFormat(dateRange.detail.toDate)]
            ],
            ["project_id", "project_name", "date", "approved_count", "pending_count", "rejected_count"]
        );
        const totals = {approved: 0, pending: 0, rejected: 0};
        this.state.dataList.forEach(data => {
            totals.approved += data.approved_count || 0;
            totals.pending += data.pending_count || 0;
            totals.rejected += data.rejected_count || 0;
        });
        this.state.totalDataCol = [totals.approved, totals.pending, totals.rejected];
        const totalSum = totals.approved + totals.pending + totals.rejected;
        this.state.maxdata = Math.max(totalSum, 5);
        this.renderChart();
    }

    renderChart() {
        if (this.chart) this.chart.destroy();

        this.chart = new Chart(
            this.chartRef.el,
            {
                type: this.props.type,
                data: {
                    labels: ["Đã cọc", "Chờ duyệt", "Từ chối"],
                    datasets: [{
                        label: 'Căn',
                        data: this.state.totalDataCol,
                        hoverOffset: 4
                    }]
                },
                options: {
                    plugins: {
                        legend: {
                            position: 'bottom',
                        },
                        title: {
                            display: false,
                            text: this.props.title,
                            padding: {
                                top: 10,
                                bottom: 30
                            },
                            font: {
                                size: 30,
                            },
                            position: 'bottom',
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            min: 0,
                            max: this.state.maxdata,
                            ticks: {
                                stepSize: Math.ceil((this.state.maxdata - this.state.mindata) / 5),
                            },
                            display: true
                        },
                    }
                }
            }
        );
    }
}

ChartRenderer.template = "vitech.ChartRenderer"
