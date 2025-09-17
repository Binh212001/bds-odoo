/** @odoo-module */

import { registry } from "@web/core/registry"
import { useService } from "@web/core/utils/hooks"
import { loadCSS,loadJS } from "@web/core/assets"

const { Component, useState, onWillStart, useRef, onMounted } = owl

export class TotalContact extends Component{
    setup(){
        this.chartRef = useRef("chart")
        this.rpc = useService("rpc");
        this.state = useState({
            title_text: this.props.title,
            total: (123450000).toLocaleString(undefined,),
            percent: 2.6,
            res : '+',
            data:{user_id:"", total_contacts:"",new_contacts:"",not_finalized_contacts:"",finalized_contacts:""},
            dataList:[],
            totalDataCol:[],
            mindata: 0,
            maxdata: 1,
            })
        this.orm = useService("orm")
        this.model = "partner.dashboard"
//        this.searchInput = useRef("search-input")



        onWillStart(async ()=>{
            await loadCSS("https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.6.0/css/all.min.css")
            await loadJS("https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js")
//            console.log(this.state.dataList[0].user_id[1])
        })
        onWillStart(async ()=>{
            await this.getAllData()
//            console.log(this.state.dataList.map((data)=>data.project_name))
//            const x = this.state.dataList.map((data)=>data[this.props.col]).sort((a,b)=>b-a)[0]
//            const y = x.sort((a,b)=>b-a)
            if(this.props.title == 'Doanh số')
                await this.compute_total_contact()

//            console.log(Math.ceil((this.state.dataList.maxdata-this.state.dataList.mindata)/5))
        })
        onMounted(()=>this.renderChart())
    }
//    async getAllData(){
//        this.state.dataList = await this.orm.searchRead(this.model,[],["user_id", "total_contacts", "new_contacts","not_finalized_contacts","finalized_contacts"])
//    }

    async compute_total_contact(){
        let data = await this.rpc('/vitech_bds_contact/get_top_contact');
        let total = data['data'].map((data)=>data['4']).reduceRight((acc, cur) => acc + cur, 0)
        this.state.total = total.toLocaleString(undefined,) + '$'
    }

    async getAllData(){
        this.state.dataList = await this.orm.searchRead(this.model,[],["user_id", "total_contacts", "new_contacts","not_finalized_contacts","finalized_contacts"])

        this.state.totalDataCol.push(this.state.dataList.map((data)=>data.new_contacts).reduceRight((acc, cur) => acc + cur, 0))
        this.state.totalDataCol.push(this.state.dataList.map((data)=>data.not_finalized_contacts).reduceRight((acc, cur) => acc + cur, 0))
        this.state.totalDataCol.push(this.state.dataList.map((data)=>data.finalized_contacts).reduceRight((acc, cur) => acc + cur, 0))
        this.state.maxdata = this.state.dataList.map((data)=>data.finalized_contacts).reduceRight((acc, cur) => acc + cur, 0)>=5?this.state.dataList.map((data)=>data.finalized_contacts).reduceRight((acc, cur) => acc + cur, 0):5

//        this.state.dataList.mindata = this.state.dataList.map((data)=>data[this.props.col]).sort((a,b)=>a-b)[0]
//        this.state.dataList.maxdata = this.state.dataList.map((data)=>data[this.props.col]).sort((a,b)=>b-a)[0]<5? 5:this.state.dataList.map((data)=>data[this.props.col]).sort((a,b)=>b-a)[0]
    }
    renderChart(){
        new Chart(
        this.chartRef.el,
        {
            type: this.props.type,
            data: {
//                labels: this.state.dataList.map((data)=>data.user_id[1]),
                labels: ['January', 'February', 'March', 'April', 'May', 'June', 'July',],

                datasets: [{
                    label: 'Căn',
//                data: this.state.dataList.map((data)=>data[this.props.col]),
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
                    categoryPercentage: 0.9, // set the percentage of the width for each category
                    barPercentage: 0.9,
                }
                ]
            },
            options: {
                    plugins: {
                        tooltip: {
                            callbacks: {
                                title: function(tooltipItems) {
                                    // Return the label (month) for the hovered item
                                    return tooltipItems[0].label;
                                },
                                label: function(tooltipItem) {
                                    // Return the value for the hovered item
                                    return tooltipItem.raw;
                                }
                            }
                        },
                        legend:{
                            position: 'bottom',
                            display: false,
                        },
                        title: {
                            display: false,
                            text: '',
                            padding: {
    //                            top: 10,
    //                            bottom: 30
                            },
                            font:{
                                size:10 ,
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
                        // forces step size to be 50 units
//                            stepSize: Math.ceil((this.state.maxdata-this.state.mindata)/5),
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
                        // forces step size to be 50 units
//                            stepSize: Math.ceil((this.state.maxdata-this.state.mindata)/5),
                        },
                        display: false
                      },
               }
            }
        }
      );
    }
}

TotalContact.template = "vitech.TotalContact"
