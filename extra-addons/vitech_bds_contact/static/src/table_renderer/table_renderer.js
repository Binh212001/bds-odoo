/** @odoo-module */

import { registry } from "@web/core/registry"
import { useService } from "@web/core/utils/hooks"

const { Component, useState, onWillStart, useRef } = owl

export class TableRendererContact extends Component{
    setup(){
        this.rpc = useService("rpc");
        this.state = useState({
            data:{user_id:"", total_contacts:"",new_contacts:"",not_finalized_contacts:"",finalized_contacts:""},
            dataList:[],
//            isEdit:false,
//            activeId: false,
            })
        this.orm = useService("orm")
        this.action= useService("action")
        this.model = "partner.dashboard"
//        this.searchInput = useRef("search-input")

        onWillStart(async ()=>{
            await this.getAllData()
//            console.log(this.state.dataList[0].user_id[1])
        })
    }
    async getAllData(){
//        this.state.dataList = await this.orm.searchRead(this.model,[],["user_id", "total_contacts", "new_contacts","not_finalized_contacts","finalized_contacts"])
        let data = await this.rpc('/vitech_bds_contact/get_top_contact');
        this.state.dataList = data['data']
//        this.state.dataList = await this.env.services.rpc({
//                model: 'partner.dashboard',
//                method: 'get_top_contact',
//                args: [],
//            });

        console.log("adad",this.state.dataList[1]['1'])
    }
}

TableRendererContact.template = "vitech.TableRendererContact"
