/** @odoo-module **/

import {ListRenderer} from "@web/views/list/list_renderer";
import {useService} from "@web/core/utils/hooks";
import {onWillUpdateProps, useState} from "@odoo/owl";

export class ListRendererForProject extends ListRenderer {
    static template = 'vitech.project.ListRenderer'
    static cardData_favor = {
        favorite_project: {
            id: false,
            title: "Dự án yêu thích",
            description: "Nhóm các dự án được tích yêu thích",
            name: "favorite_project",
            type: 'province',
            img_name: 'div.elementor-element.png',
            groupBy: {}
        },
    }
    static cardData = {
        filter_hanoi: {
            id: false,
            title: "Hà Nội",
            description: "Nhóm các dự án theo TP.Hà Nội",
            name: "filter_hanoi",
            type: 'province',
            img_name: 'Hanoi.png',
            groupBy: {group_by_districts: {id: false, name: 'group_by_districts'}}
        },
        filter_hcm: {
            id: false,
            title: "TP.Hồ Chí Minh",
            description: "Nhóm các dự án theo TP.Hồ Chí Minh",
            name: "filter_hcm",
            type: 'province',
            img_name: 'ho-chi-minh.png',
            groupBy: {group_by_districts: {id: false, name: 'group_by_districts'}}

        },
        filter_haiphong: {
            id: false,
            title: "Hải Phòng",
            description: "Nhóm các dự án theo TP.Hải Phòng",
            name: "filter_haiphong",
            type: 'province',
            img_name: 'hai-phong.png',
            groupBy: {group_by_districts: {id: false, name: 'group_by_districts'}}

        },
        filter_danang: {
            id: false,
            title: "Đà Nẵng",
            description: "Nhóm các dự án theo TP.Đà Nẵng",
            name: "filter_danang",
            type: 'province',
            img_name: 'da-nang.png',
            groupBy: {group_by_districts: {id: false, name: 'group_by_districts'}}

        },
//        filter_north_region: {
//            id: false,
//            title: "Miền Bắc",
//            description: "Nhóm các dự án theo Miền Bắc",
//            name: "filter_north_region",
//            type: 'region',
//            img_name: 'mien-bac.png',
//            groupBy: {
//                group_by_provinces: {id: false, name: 'group_by_provinces'},
//                group_by_districts: {id: false, name: 'group_by_districts'},
//            }
//
//
//        },
//        filter_middle_region: {
//            id: false,
//            title: "Miền Trung",
//            description: "Nhóm các dự án theo Miền Trung",
//            name: "filter_middle_region",
//            type: 'region',
//            img_name: 'mien-trung.png',
//            groupBy: {
//                group_by_provinces: {id: false, name: 'group_by_provinces'},
//                group_by_districts: {id: false, name: 'group_by_districts'},
//            }
//
//
//        },
//        filter_south_region: {
//            id: false,
//            title: "Miền Nam",
//            description: "Nhóm các dự án theo Miền Nam",
//            name: "filter_south_region",
//            type: 'region',
//            img_name: 'mien-nam.png',
//            groupBy: {
//                group_by_provinces: {id: false, name: 'group_by_provinces'},
//                group_by_districts: {id: false, name: 'group_by_districts'},
//            }
//        },

    }
    static cardDataRegion = {
        filter_north_region: {
            id: false,
            title: "Miền Bắc",
            description: "Nhóm các dự án theo Miền Bắc",
            name: "filter_north_region",
            type: 'region',
            img_name: 'mien-bac.png',
            groupBy: {
                group_by_provinces: {id: false, name: 'group_by_provinces'},
                group_by_districts: {id: false, name: 'group_by_districts'},
            }


        },
        filter_middle_region: {
            id: false,
            title: "Miền Trung",
            description: "Nhóm các dự án theo Miền Trung",
            name: "filter_middle_region",
            type: 'region',
            img_name: 'mien-trung.png',
            groupBy: {
                group_by_provinces: {id: false, name: 'group_by_provinces'},
                group_by_districts: {id: false, name: 'group_by_districts'},
            }


        },
        filter_south_region: {
            id: false,
            title: "Miền Nam",
            description: "Nhóm các dự án theo Miền Nam",
            name: "filter_south_region",
            type: 'region',
            img_name: 'mien-nam.png',
            groupBy: {
                group_by_provinces: {id: false, name: 'group_by_provinces'},
                group_by_districts: {id: false, name: 'group_by_districts'},
            }
        },
    }

    setup() {

        super.setup();
        this._initIdForData()
        this.action = useService('action')
        this.model = this.props.list.resModel;
        this.target = this.action.currentController?.action.target;
        // this.target2 = this.props.info.mode
        this.action_model = this.action.currentController?.action.res_model;

        this.state = useState({
            ...this.state,
            is_group_picker_show: this.props.info?.mode,
        })
        onWillUpdateProps(() => {
            this.state.is_group_picker_show = false;
        })
    }

    _initIdForData() {
        this.filterItems.forEach((item) => {
            const data = ListRendererForProject.cardData[item.name]
            if (data) {
                data.id = item.id
                this.groupByItems.forEach(group => {
                    const grData = data.groupBy[group.name]
                    if (grData) {
                        grData.id = group.id
                    }
                })

            }
        })
        this.filterItems.forEach((item) => {
            const data = ListRendererForProject.cardData_favor[item.name]
            if (data) {
                data.id = item.id
                this.groupByItems.forEach(group => {
                    const grData = data.groupBy[group.name]
                    if (grData) {
                        grData.id = group.id
                    }
                })

            }
        })
        this.filterItems.forEach((item) => {
            const data = ListRendererForProject.cardDataRegion[item.name]
            if (data) {
                data.id = item.id
                this.groupByItems.forEach(group => {
                    const grData = data.groupBy[group.name]
                    if (grData) {
                        grData.id = group.id
                    }
                })

            }
        })
    }

    get listCardItem() {
        return Object.values(ListRendererForProject.cardData)
    }

    get listCardItemFavor() {
        return Object.values(ListRendererForProject.cardData_favor)
    }

    get listCardItemRegion() {
        return Object.values(ListRendererForProject.cardDataRegion)
    }

    get groupByItems() {
        return this.env.searchModel.getSearchItems(
            (searchItem) =>
                ["groupBy"].includes(searchItem.type) && !searchItem.isProperty
        );
    }

    get filterItems() {
        return this.env.searchModel.getSearchItems((searchItem) =>
            ["filter"].includes(searchItem.type)
        );
    }

    cardClick = (e, item) => {
        const toggleSearchItem = this.env.searchModel.toggleSearchItem.bind(this.env.searchModel)
        toggleSearchItem(item.id)
        Object.values(item.groupBy).forEach(group => toggleSearchItem(group.id))
    }
}

ListRenderer.props = [
    "activeActions?",
    "list",
    "archInfo",
    "openRecord",
    "evalViewModifier",
    "onAdd?",
    "cycleOnTab?",
    "allowSelectors?",
    "editable?",
    "onOpenFormView?",
    "noContentHelp?",
    "nestedKeyOptionalFieldsData?",
    "onOptionalFieldsChanged?",
    "info?"
];
