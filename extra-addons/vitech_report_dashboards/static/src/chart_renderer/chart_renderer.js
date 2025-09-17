/** @odoo-module */

import {loadJS} from "@web/core/assets"
import {useBus, useService} from '@web/core/utils/hooks';
import {OdooConvert} from "@vitech_real_estate_core/utils/odoo_date";
const {Component, useState, onWillStart, useRef, onMounted} = owl

export class ChartRendererSale extends Component {
    setup() {
        this.rpc = useService("rpc");
        this.companyService = useService("company");
        // this.companySelector = useState(this.env.companySelector);
        useBus(this.env.bus, 'call-child-method-chart', this.getDataByDateRange);
        this.chartRef = useRef("chart")
        this.chart = null
        onWillStart(async () => {
            await loadJS("https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js")
        })
        this.state = useState({
            data: {
                user_id: "",
                total_contacts: "",
                new_contacts: "",
                not_finalized_contacts: "",
                finalized_contacts: ""
            },
            dataList: [],
            totalDataCol: [],
            mindata: 0,
            maxdata: 1,
            total: 0,
            current_company: this.companyService.currentCompany,
            // isEdit:false,
            // activeId: false,
        })
        this.orm = useService("orm")
        this.model = "partner.dashboard"
        // this.searchInput = useRef("search-input")

        onWillStart(async () => {
            await this.getAllData(this.props.api)
            // const x = this.state.dataList.map((data)=>data[this.props.col]).sort((a,b)=>b-a)[0]
            // const y = x.sort((a,b)=>b-a)
        })
        onMounted(() => this.renderChart())
    }

    getDataByDateRange(data) {
        this.getAllDataSearch(data)
    }

    willUnmount() {
        this.env.bus.off('call-child-method-chart', this);
    }

    async getAllDataSearch(paramInput) {
        let params = {
            company: this.state.current_company,
            year: paramInput.detail.year,
            fromDate: OdooConvert.convertToOdooDateFormat(paramInput.detail.fromDate),
            toDate: OdooConvert.convertToOdooDateFormat(paramInput.detail.toDate),
        }
        if (this.props.title == 'Số Unit bán theo dự án') {
            let data = await this.rpc('/vitech_bds_contact/get_record_unit_project_filter', params);
            let total = data['data'].map((data) => data['2']).reduceRight((acc, cur) => acc + cur, 0)
            this.state.total = total.toLocaleString(undefined,) + '$'
            this.state.dataList = data['data']
        } else {
            if (this.props.title == 'Doanh số theo năm') {
                let data = await this.rpc('/vitech_bds_contact/get_price_in_year_filter', params);
                debugger
                let total = data['data'].map((data) => data['1']).reduceRight((acc, cur) => acc + cur, 0)
                this.state.dataList = data['data']
                this.state.maxdata = this.state.dataList.map((data) => data['1']).sort((a, b) => b - a)[0] < 5 ? 5 : this.state.dataList.map((data) => data['1']).sort((a, b) => b - a)[0]
                if (this.props.is_price) {
                    this.state.currency_symbol = data['currency_symbol']
                }
            }
        }
        this.renderChart()
    }

    async getAllData(api) {
        let company = this.state.current_company
        if (this.props.title == 'Số Unit bán theo dự án') {
            let data = await this.rpc('/vitech_bds_contact/get_record_unit_project', {company});
            let total = data['data'].map((data) => data['2']).reduceRight((acc, cur) => acc + cur, 0)
            this.state.total = total.toLocaleString(undefined,)
            this.state.dataList = data['data']
        } else {
            if (this.props.title == 'Doanh số theo năm') {
                let data = await this.rpc('/vitech_bds_contact/get_price_in_year', {company});
                let total = data['data'].map((data) => data['1']).reduceRight((acc, cur) => acc + cur, 0)
                this.state.dataList = data['data']
                this.state.maxdata = this.state.dataList.map((data) => data['1']).sort((a, b) => b - a)[0] < 5 ? 5 : this.state.dataList.map((data) => data['1']).sort((a, b) => b - a)[0]
                if (this.props.is_price) {
                    this.state.currency_symbol = data['currency_symbol']
                }
            }
        }
    }

    renderChart() {
        try {
            if (!this.chartRef || !this.chartRef.el) {
                console.error('Chart reference is not defined');
                return;
            }

            if (!this.state.dataList || this.state.dataList.length === 0) {
                console.error('Data list is empty or not defined');
                return;
            }
            const chartData = {
                doughnut: {
                    labels: this.state.dataList.length != 0 ? this.state.dataList.map((data) => data['1']) : [""],
                    datasets: [{
                        label: 'Sản phẩm',
                        data: this.state.dataList.length != 0 ? this.state.dataList.map((data) => data['2']) : [0],
                        hoverOffset: 4,
                        borderWidth: 0,
                        borderAlign: 'inner',
                    }],
                },
                line: {
                    labels: this.state.dataList.map((data) => data['0']),
                    datasets: [{
                        label: this.state.currency_symbol,
                        data: this.state.dataList.map((data) => data['1']),
                        hoverOffset: 4,
                        tension: 0.5,
                    }]
                }
            };

            const chartOptions = {
                doughnut: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '80%',
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                boxWidth: 20,
                                padding: 50,
                                font: {
                                    size: 14,
                                },
                                usePointStyle: true,
                                pointStyle: 'circle',
                            }
                        },
                        title: {
                            display: false,
                            text: this.props.title,
                        }
                    }
                },
                line: {
                    plugins: {

                        legend: {
                            position: 'bottom',
                            // labels: {
                            //     usePointStyle: true,
                            //     pointStyle: 'line',
                            // }
                        },
                        title: {
                            display: false,
                            text: this.props.title,
                        }
                    },
                    scales: {
                        y: {
                            grid: {
                                display: true,
                                drawBorder: true,
                            },
                            border: {
                                dash: [4, 4],
                            },
                            beginAtZero: true,
                            min: 0,
                            max: this.state.dataList ? this.state.dataList : 5,
                            ticks: {
                                display: this.props.type === 'line',
                            },
                        },
                        x: {
                            grid: {
                                display: false,
                                border: false,
                            },
                            title: {
                                display: true,
                                text: 'Tháng',
                            }
                        }
                    }
                }
            };
            const totald = this.state.dataList.reduce((acc, value) => acc + value[2], 0);

            const chartPlugins = {
                doughnut: [{
                    beforeDraw: function (chart) {
                        const width = chart.width,
                            height = chart.height,
                            ctx = chart.ctx;
                        ctx.save();
                        const centerX = (chart.chartArea.left + chart.chartArea.right) / 2;
                        const centerY = (chart.chartArea.top + chart.chartArea.bottom) / 2;

                        // Tính toán kích thước font dựa trên kích thước biểu đồ
                        const fontSize = (Math.min(width, height) / 20).toFixed(2); // Kích thước font linh hoạt
                        ctx.font = `${fontSize}px sans-serif`;
                        ctx.textAlign = 'center';
                        ctx.textBaseline = 'middle';

                        const text = "Tổng sản phẩm";
                        ctx.fillStyle = '#848A9C';
                        ctx.fillText(text, centerX, centerY - 20); // Đặt text 1 ở vị trí phía trên tâm
                        const text2 = totald; // Giá trị tổng sản phẩm, đảm bảo biến này có giá trị
                        ctx.fillStyle = "black";
                        ctx.fillText(text2, centerX, centerY + 20); // Đặt text 2 ngay dưới text 1
                        ctx.restore();
                    },
                    afterDatasetsDraw: function (chart) {
                        const ctx = chart.ctx;
                        const width = chart.width;
                        const height = chart.height;
                        const fontSize = (Math.min(width, height) / 25).toFixed(2);
                        chart.data.datasets.forEach((dataset, i) => {
                            const meta = chart.getDatasetMeta(i);
                            if (!meta.hidden) {
                                meta.data.forEach((element, index) => {
                                    // Lấy giá trị của dataset và tính phần trăm
                                    const data = dataset.data[index];
                                    const total = dataset.data.reduce((acc, value) => acc + value, 0);
                                    const percentage = Math.round((data / total) * 100);

                                    ctx.font = `${fontSize}px sans-serif`;
                                    const position = element.tooltipPosition();
                                    ctx.fillStyle = 'white';
                                    // ctx.font = '14px sans-serif';
                                    ctx.textAlign = 'center';
                                    ctx.textBaseline = 'middle';
                                    ctx.fillText(percentage + '%', position.x, position.y);
                                });
                            }
                        });
                    }
                }],
                line: {}
            };

            const chartType = this.props.type;

            if (chartType === 'doughnut' || chartType === 'line') {
                if (this.chart) {
                    this.chart.data = chartData[chartType]
                    this.chart.options = chartOptions[chartType],
                        this.chart.update();
                } else {
                    this.chart = new Chart(
                        this.chartRef.el,
                        {
                            type: chartType,
                            data: chartData[chartType],
                            options: chartOptions[chartType],
                            plugins: chartPlugins[chartType],
                        }
                    );
                }
            } else {
                console.error('Unsupported chart type: ', chartType);
            }
        } catch (error) {
            console.error('Error rendering chart: ', error);
        }
    }
}

ChartRendererSale.template = "vitech.ChartRendererSale"
