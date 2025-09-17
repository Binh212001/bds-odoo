/** @odoo-module */

import { registry } from "@web/core/registry"
import { loadJS } from "@web/core/assets"
import { useService } from "@web/core/utils/hooks"

const { Component, useState, onWillStart, useRef, onMounted } = owl

export class ChartRendererContact extends Component {
    setup(){
        this.chartRef = useRef("chart")
        onWillStart(async ()=>{
            await loadJS("https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js")
        })
        this.state = useState({
            data:{user_id:"", total_contacts:"",new_contacts:"",not_finalized_contacts:"",finalized_contacts:""},
            dataList:[],
            totalDataCol:[],
            mindata: 0,
            maxdata: 1,
//            isEdit:false,
//            activeId: false,
        })
        this.orm = useService("orm")
        this.model = "partner.dashboard"
//        this.searchInput = useRef("search-input")

        onWillStart(async ()=>{
            await this.getAllData()
//            console.log(this.state.dataList.map((data)=>data.project_name))
//            const x = this.state.dataList.map((data)=>data[this.props.col]).sort((a,b)=>b-a)[0]
//            const y = x.sort((a,b)=>b-a)
            console.log(Math.ceil((this.state.dataList.maxdata-this.state.dataList.mindata)/5))
        })
        onMounted(()=>this.renderChart())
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
              labels: ["Contact mới","Contact chưa chốt","Contact đã chốt"],
              datasets: [{
                label: 'Căn',
//                data: this.state.dataList.map((data)=>data[this.props.col]),
                data: this.state.totalDataCol,
//                data: [65, 59, 80, 81, 56, 55, 40],
                hoverOffset: 4
              }
              ]
            },
            options: {
                plugins: {
                    legend:{
                        position: 'top',
                    },
                    title: {
                        display: false,
                        text: this.props.title,
//                        padding: {
//                            top: 10,
//                            bottom: 30
//                        },
//                        font:{
//                            size:30,
//                        },
//                        position: 'bottom',

                    }

            },
            scales: {
                    y: {
                        beginAtZero: true,
                        min: 0,
                        max: this.state.maxdata +2,
                        ticks: {
                            display : this.props.type=="bar"? true:false,
                        // forces step size to be 50 units
                            stepSize: Math.ceil((this.state.maxdata-this.state.mindata)/5),
                        },
                        display : this.props.type=="bar"? true:false,
                      },
            }
            },
        }
      );
    }
}

ChartRendererContact.template = "vitech.ChartRendererContact"