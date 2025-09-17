/** @odoo-module */
import {useBus, useService} from '@web/core/utils/hooks';
import {loadCSS, loadJS} from "@web/core/assets"
import {OdooConvert} from "@vitech_real_estate_core/utils/odoo_date";
const {Component, useState, onWillStart} = owl

export class TotalSale extends Component {
    static props = {
        title: {type: String, optional: true},
        api: {type: String, optional: true},
        api_search: {type: String, optional: true},
        is_price: {type: Number, optional: true},
        type: {type: String, optional: true},
        backgroundColor: {type: String, optional: true},
    };

    setup() {
        // this.chartRef = useRef("chart")
        this.rpc = useService("rpc");
        this.companyService = useService("company");
        useBus(this.env.bus, 'call-child-method-total', this.getDataByDateRange);
        // this.companySelector = useState(this.env.companySelector);
        this.state = useState({
            title_text: this.props.title,
            total: (123450000).toLocaleString(undefined,),
            percent: 2.6,
            res: '+',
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
            is_price: this.props.is_price,
            currency_symbol: "",
            current_company: this.companyService.currentCompany,
        })
        this.orm = useService("orm")
        this.model = "partner.dashboard"

        onWillStart(async () => {
            await loadCSS("https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/css/all.min.css")
            await loadJS("https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js")
        })
        onWillStart(async () => {
            // await this.getAllData()
            // const x = this.state.dataList.map((data)=>data[this.props.col]).sort((a,b)=>b-a)[0]
            // const y = x.sort((a,b)=>b-a)
            await this.compute_total_unit_lock(this.props.api)
        })
        //onMounted(() => this.renderChart())
    }

    // async getAllData(){
    //     this.state.dataList = await this.orm.searchRead(this.model,[],["user_id", "total_contacts", "new_contacts","not_finalized_contacts","finalized_contacts"])
    // }
    getDataByDateRange(data) {
        this.getAllDataSearch(this.props.api_search, data)
    }

    async compute_total_unit_lock(api) {
        let param = {company: this.state.current_company}
        let data = await this.rpc(api, param);
        let total = data['data'][0]
        if (this.props.is_price) {
            this.state.currency_symbol = data['currency_symbol']
        }
        this.state.total = (total ? total.toLocaleString(undefined,) : 0)
    }

    async getAllDataSearch(api, paramInput) {
        let params = {
            company: this.state.current_company,
            fromDate: OdooConvert.convertToOdooDateFormat(paramInput.detail.fromDate),
            toDate: OdooConvert.convertToOdooDateFormat(paramInput.detail.toDate),
        }
        let data = await this.rpc(api, params);
        let total = data['data'][0]
        if (this.props.is_price) {
            this.state.currency_symbol = data['currency_symbol']
        }
        this.state.total = (total ? total.toLocaleString(undefined,) : 0)
    }


    // async getAllData() {
    //     this.state.dataList = await this.orm.searchRead(this.model, [], ["user_id", "total_contacts", "new_contacts", "not_finalized_contacts", "finalized_contacts"])
    //     this.state.totalDataCol.push(this.state.dataList.map((data) => data.new_contacts).reduceRight((acc, cur) => acc + cur, 0))
    //     this.state.totalDataCol.push(this.state.dataList.map((data) => data.not_finalized_contacts).reduceRight((acc, cur) => acc + cur, 0))
    //     this.state.totalDataCol.push(this.state.dataList.map((data) => data.finalized_contacts).reduceRight((acc, cur) => acc + cur, 0))
    //     this.state.maxdata = this.state.dataList.map((data) => data.finalized_contacts).reduceRight((acc, cur) => acc + cur, 0) >= 5 ? this.state.dataList.map((data) => data.finalized_contacts).reduceRight((acc, cur) => acc + cur, 0) : 5
    //     this.state.dataList.mindata = this.state.dataList.map((data) => data[this.props.col]).sort((a, b) => a - b)[0]
    //     this.state.dataList.maxdata = this.state.dataList.map((data) => data[this.props.col]).sort((a, b) => b - a)[0] < 5 ? 5 : this.state.dataList.map((data) => data[this.props.col]).sort((a, b) => b - a)[0]
    // }

    renderChart() {
        new Chart(
            this.chartRef.el,
            {
                type: this.props.type,
                data: {
                    labels: ['January', 'February', 'March', 'April', 'May', 'June', 'July',],

                    datasets: [{
                        label: 'Căn',
                        backgroundColor: [
                            'rgba(72,209,204)',
                            'rgba(72,209,204)',
                            'rgba(72,209,204)',
                            'rgba(72,209,204)',
                            'rgba(72,209,204)',
                            'rgba(72,209,204)',
                            'rgba(72,209,204)'
                        ],
                        data: [65, 59, 80, 81, 56, 55, 40],
                        barThickness: 8,
                        categoryPercentage: 0.9,
                        barPercentage: 0.9,
                    }
                    ]
                },
                options: {
                    plugins: {
                        tooltip: {
                            callbacks: {
                                title: function (tooltipItems) {
                                    return tooltipItems[0].label;
                                },
                                label: function (tooltipItem) {
                                    return tooltipItem.raw;
                                }
                            }
                        },
                        legend: {
                            position: 'bottom',
                            display: false,
                        },
                        title: {
                            display: false,
                            text: '',
                            padding: {},
                            font: {
                                size: 10,
                            },
                            position: 'bottom',
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            min: 0,
                            ticks: {
                                display: false,
                            },
                            display: false
                        },
                        x: {
                            beginAtZero: true,
                            min: 0,
                            title: {
                                display: false,
                                text: 'Months',
                            },
                            ticks: {
                                display: false,
                            },
                            display: false
                        },
                    }
                }
            }
        );
    }
}

TotalSale.template = "vitech.TotalSale"
