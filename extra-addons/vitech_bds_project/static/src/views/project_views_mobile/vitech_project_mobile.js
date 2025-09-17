/** @odoo-module */

import { registry } from "@web/core/registry"
import { loadJS, loadCSS} from "@web/core/assets"
import {ListRenderer} from "@web/views/list/list_renderer";
import {useService} from "@web/core/utils/hooks";
import {onWillUpdateProps} from "@odoo/owl";
import { evaluateBooleanExpr } from "@web/core/py_js/py";
// import { SearchBar } from "@web/search/search_bar/search_bar";
// import { useSearchBarToggler } from "@web/search/search_bar/search_bar_toggler";
const { Component, onWillStart, useRef, onMounted, useState,useEffect } = owl
import { EventBus } from "@odoo/owl";

export class VitechRealEstateProjectMobile extends ListRenderer{

    setup() {
        super.setup();
        this.orm = useService("orm")
        this.action = useService("action");
        this.viewService = useService("view");
        this.ui = useService("ui")
        this.currentCompany = useService("company").activeCompanyIds;
        // console.log(this.currentCompany)
        // this.searchBarToggler = useSearchBarToggler();
        this.state = useState({
            data: {
                data_project: [],
                data_region: [],
                data_provinces: [],
                data_dictricts: [],
                data_ward: [],
            },
            data_raw: [],
            model: {
                project: 'vitech.real.estate.project',
                region: 'vitech.vietnam.regions',
                provinces: 'vitech.vietnam.provinces',
                dictricts: 'vitech.vietnam.districts',
                ward: 'vitech.vietnam.wards',
                unit: 'vitech.real.estate.unit'
            },
            model_level: {
                '0': 'vitech.vietnam.regions',
                '1': 'vitech.vietnam.provinces',
                '2': 'vitech.vietnam.districts',
                '3': 'vitech.vietnam.wards',
            },
            img_src: {
                '0': '/vitech_bds_project/static/img/group28518.png',
                '1': '/vitech_bds_project/static/img/group28524.png',
                '2': '/vitech_bds_project/static/img/group28540.png',
                '3': '/vitech_bds_project/static/img/group28540.png',
                // '4': 'vitech.vietnam.wards',
            },
            level: 0,
            domain: '',
            title:'Dự án',
            query: '',
            suggestions: [
                { label: "Tên", value: "name" },
                { label: "Mã căn", value: "code" },
                { label: "Toà nhà", value: "building" }
            ],
            filteredSuggestions: [],
            showDropdown: false,
            ...this.state,
            is_group_picker_show: this.props.info?.mode,
            isSmall: this.ui.isSmall
        })
        this.formViewId = 1

        onWillStart( () => {
             this.loadData()
        })

        onMounted(() => {
        })
        this.list_call = []

        useEffect(() => {
            this.fill_data(this.state.level)
            // this.get_img_src(this.state.level)
            // console.log(this.get_img_src(0))
            // console.log(this.state.data)
        }, () => [
            this.state.data.data_region,
            this.state.data.data_project,
            this.state.data.data_provinces,
            this.state.data.data_dictricts,
            this.state.data.data_ward,
            this.state.level,
            this.state.title]);
        onWillUpdateProps(() => {
            this.state.is_group_picker_show = false;
        })
    }

    async loadData(){
        // var data_project =  this.orm.searchRead(this.state.model.project, [], ["id","name", "code", "type", "unit_ids", "permanent_address", "region_id", "province_id", "district_id", "ward_id", "home_number", "is_readonly", "unit_count", "company_id", "is_favorite", "automatic_unlocking", "unlocking_duration", "active"])
        // var data_region =  this.orm.searchRead(this.state.model.region, [], ["id","name", "code", "count_unit","project_ids"])
        // var data_provinces =  this.orm.searchRead(this.state.model.provinces, [], ["id","name", "code","region_id", "count_unit","project_ids" ])
        // var data_dictricts =  this.orm.searchRead(this.state.model.dictricts, [], ["id","name", "code", "province_id", "count_unit", "project_ids"])
        // var data_ward =  this.orm.searchRead(this.state.model.ward, [], ["id","name", "code", "district_id","count_unit", "project_ids"])
        const [data_region, data_project, data_provinces, data_dictricts, data_ward] = await Promise.all([
            this.orm.searchRead(this.state.model.region, [], ["id", "name", "code", "count_unit", "project_ids"]),
            this.orm.searchRead(this.state.model.project, [['company_id', 'in', this.currentCompany]], ["id", "name", "code", "type", "unit_ids", "permanent_address", "region_id", "province_id", "district_id", "ward_id", "home_number", "is_readonly", "unit_count", "company_id", "is_favorite", "automatic_unlocking", "unlocking_duration", "active"]),
            this.orm.searchRead(this.state.model.provinces, [], ["id", "name", "code", "region_id", "count_unit", "project_ids"]),
            this.orm.searchRead(this.state.model.dictricts, [['project_ids','!=', false]], ["id", "name", "code", "province_id", "count_unit", "project_ids"]),
            this.orm.searchRead(this.state.model.ward, [['project_ids','!=', false]], ["id", "name", "code", "district_id", "count_unit", "project_ids"])
        ]);

        this.state.data.data_region = await data_region
        this.state.data.data_project = await data_project
        this.state.data.data_provinces = await data_provinces
        this.state.data.data_dictricts = await data_dictricts
        this.state.data.data_ward = await data_ward
    }

    get_img_src(level){
        return this.state.img_src[level.toString()]
    }

    get_inside_record(id){
        this.list_call.push(id)
        // this.fill_data(this.state.level + 1)
        this.state.level += 1
        this.state.title = this.get_title()
        // console.log(this.list_call)
    }
    get_title(){
        if(this.state.level == 0){
            return 'Dự án'
        }
        if(this.state.level == 1){
            var id = this.list_call[this.list_call.length - 1]
            var region = this.state.data?.data_region.find(obj => obj.id === id);
            return region.name
        }
        if(this.state.level == 2){
            var id =this.list_call[this.list_call.length - 1]
            var region = this.state.data?.data_provinces.find(obj => obj.id === id);
            return region.name
        }
        if(this.state.level == 3){
            var id = this.list_call[this.list_call.length - 1]
            var region = this.state.data?.data_dictricts.find(obj => obj.id === id);
            return region.name
        }
        if(this.state.level == 4){
            var id = this.list_call[this.list_call.length - 1]
                var region = this.state.data?.data_ward.find(obj => obj.id === id);
            return region.name
        }
    }
    call_back_data(){
        if(this.state.level == 0) {
            this.state.is_group_picker_show = false
            return false
        }
        this.list_call.pop()
        // this.fill_data(this.state.level + 1)
        this.state.level -= 1
        this.state.title = this.get_title()
        // console.log(this.list_call)
    }

    async fill_data(level) {
        this.state.level = level
        // console.log(this.list_call)
        var data_return = []
        var data_out = []
        var data_missing = []
        var id_pop = this.list_call[this.list_call.length - 1]
        // this.state.list_call.pop()
        var id_domain = id_pop
        if (this.state.level === 0) {
            this.state.data_raw = []
            // lọc record của thành phố theo vùng miền
            data_return = this.state.data.data_region
            data_out = this.state.data.data_project
            // lọc record của của unit theo vùng miền nhưng ko có thành phố
            data_missing = this.state.data.data_project.filter(record => record.region_id[0] == null && record.unit_count)
        }
        if (this.state.level === 1) {
            // lọc record của thành phố theo vùng miền
            data_return = this.state.data.data_provinces.filter(record => record.region_id[0] == id_domain && record.count_unit != 0)
            if (data_return) {
                data_out = this.state.data.data_project.filter(record => record.region_id[0] == id_domain)
                // console.log('data_out', data_out)
            }
            // lọc record của của unit theo vùng miền nhưng ko có thành phố
            data_missing = this.state.data.data_project.filter(record => record.region_id[0] == id_domain && record.province_id[0] == null && record.unit_count)
        }
        if (this.state.level === 2) {
            data_return = this.state.data.data_dictricts.filter(record => record.province_id[0] == id_domain && record.count_unit != 0)
            if (data_return) {
                data_out = this.state.data.data_project.filter(record => record.province_id[0] == id_domain)
                // console.log('data_out', data_out)
            }
            data_missing = this.state.data.data_project.filter(record => record.province_id[0] == id_domain && record.district_id[0] == null && record.unit_count)
        }
        if (this.state.level === 3) {
            data_return = this.state.data.data_ward.filter(record => record.district_id[0] == id_domain && record.count_unit != 0)
            if (data_return) {
                data_out = this.state.data.data_project.filter(record => record.district_id[0] == id_domain)
                // console.log('data_out', data_out)
            }
            data_missing = this.state.data.data_project.filter(record => record.ward_id[0] == id_domain && record.ward_id[0] == null && record.unit_count)
        }
        if (this.state.level === 4) {
            data_return = null
            data_out = this.state.data.data_project.filter(record => record.ward_id[0] == id_domain && record.unit_count)
            data_missing = null
        }
        // console.log('level',this.state.level)
        // console.log('level',data_return)
        if (this.state.level >= 4 || (data_return.length == 0 && this.state.level != 0) && data_out != null) {
            // console.log('level',this.state.level)
            // console.log('data_outt',data_out)
            var ids = data_out.map(obj => obj.id)
            // console.log(ids)
            // await this.orm.call("vitech.real.estate.unit", "get_form_view_id", [1, ids], {})
            var view_id = await this.orm.call("vitech.real.estate.unit", "get_formview_id",[[]])
            // console.log(view_id)
            this.action.doAction({
                name:   ("Dự án"),
                type: "ir.actions.act_window",
                view_mode: "list,form",
                views: [
                    [view_id, "list"],
                    [false, "form"],
                ],
                target: "current",
                res_model: 'vitech.real.estate.unit',
                domain: [["project_id", "in", ids],['company_id', 'in', this.currentCompany]],
                // context: { create: false },
            })
            this.state.is_group_picker_show = false
            return true
        }
        // console.log('data_out', data_out)
        this.state.data_raw = {
            data_return: data_return,
            data_out: data_out,
            data_missing: data_missing,
        }
    }

    onclick_data_missing(id){
        this.action.doAction({
                name:("Danh sách bảng hàng"),
                type: "ir.actions.act_window",
                view_mode: "list,form",
                views: [
                    [false, "list"],
                    [false, "form"],
                ],
                target: "current",
                res_model: 'vitech.real.estate.unit',
                domain: [["project_id", "=", id],['company_id', 'in', this.currentCompany]],
                help: "<p>Không có bảng hàng nào trong dự án này</p>",
                // context: { create: false },
            })
    }

    async onEnterKey(event) {
        if (event.key === "Enter") {
            alert(`Bạn đã nhấn Enter để tìm kiếm: ${this.state.searchQuery}`);
            await this.on_search_data(this.state.searchQuery)
            // Ở đây, bạn có thể gọi các phương thức khác để xử lý dữ liệu tìm kiếm
        }
    }

    onInput(event) {
        // console.log("check")
        this.state.searchQuery = event.target.value;
        this.state.query = event.target.value;
        this.filterSuggestions();
        this.state.showDropdown = this.state.query.length > 0;
    }

    filterSuggestions() {
        // console.log("check2")
        const query = this.state.query.toLowerCase();
        this.state.filteredSuggestions = this.state.suggestions.map((suggestion) => ({
            ...suggestion,
            displayText: `${suggestion.label} cho: ${this.state.query}`
        }));
        this.state.showDropdown = false;
    }

    onSuggestionClick(suggestion) {
        this.on_search_data_dropdown(this.state.query,suggestion.value)
        this.state.showDropdown = false;
    }

    async on_search_data_dropdown(str_seach,type){

        // var data_search = await this.orm.searchRead('vitech.real.estate.unit', [[type,'=ilike', '%'+str_seach+'%']], ["id", "name", "code"])
        // var ids = data_search.map(obj => obj.id)
        this.action.doAction({
            name:   ("Danh sách bảng hàng"),
            type: "ir.actions.act_window",
            view_mode: "list,form",
            views: [
                [false, "list"],
                [false, "form"],
            ],
            target: "current",
            res_model: 'vitech.real.estate.unit',
            domain: [[type,'=ilike', '%'+str_seach+'%'],['company_id', 'in', this.currentCompany]],
            help: "<p>Không có bảng hàng nào trong dự án này</p>",
            // context: { create: false },
        })
        // else{
        //     alert(`Không thấy dữ liệu phù hợp với yêu cầu: ${this.state.searchQuery}`);
        // }
    }

    hideDropdown() {
        this.state.showDropdown = false;
    }

    async on_search_data(str_seach){
        var data_search = await this.orm.searchRead(this.state.model.unit, ['|',['name','ilike', str_seach],['code','ilike', str_seach],['building','ilike', str_seach]], ["id", "name", "code"])
        var ids = data_search.map(obj => obj.id)
        if( data_search.length != 0){
            this.action.doAction({
                name:   ("Danh sách bảng hàng"),
                type: "ir.actions.act_window",
                view_mode: "list,form",
                views: [
                    [false, "list"],
                    [false, "form"],
                ],
                target: "current",
                res_model: 'vitech.real.estate.unit',
                domain: [["project_id", "in", ids]],
                help: "<p>Không có bảng hàng nào trong dự án này</p>",
                // context: { create: false },
            })
        }
    }

    create_new_unit(){
        this.action.doAction({
                name:   ("Danh sách bảng hàng"),
                type: "ir.actions.act_window",
                view_mode: "form",
                views: [
                    [false, "form"],
                ],
                target: "current",
                res_model: 'vitech.real.estate.unit',
                // domain: [["project_id", "in", ids]],
                help: "<p>Không có bảng hàng nào trong dự án này</p>",
                // context: { create: false },
            })
    }

    evalInvisible(invisible, record) {
        return evaluateBooleanExpr(invisible, record.evalContextWithVirtualIds);
    }
}

VitechRealEstateProjectMobile.template = "vitech.VitechRealEstateProjectMobile"
