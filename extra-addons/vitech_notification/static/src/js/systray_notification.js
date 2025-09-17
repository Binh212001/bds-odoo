/** @odoo-module **/
import {registry} from "@web/core/registry";
import {useService} from "@web/core/utils/hooks";
import {Component, useState, useRef, EventBus,useEffect} from "@odoo/owl";
import {Dropdown} from "@web/core/dropdown/dropdown";
import {hasTouch} from "@web/core/browser/feature_detection";
import {NotificationItem} from "@mail/core/web/notification_item";
import {useNotificationsSystray} from "../utils/common/hooks";
import {busService} from "@bus/services/bus_service";

const {DateTime} = luxon;

// import {registry} from "@web/core/registry";
//
// const myService = {
//     dependencies: ['bus_service'], start(_, {bus_service}) {
//         console.log('Add notification')
//         bus_service.addChannel('my-event') // New channel
//         bus_service.addEventListener('notification', ({detail: notifications}) => {
//             console.log({notifications})
//             for (const {payload, type} ofnotifications
//         )
//             {
//                 if (type === "my-event") {
//                     this.myEventHandler(payload)
//                 }
//             }
//         });
//         bus_service.addEventListener('connect', () => {
//             console.log('Connected')
//         });
//         bus_service.start();
//     },
//     myEventHandler(event) {
//         console.log({event});
//     }
// };
// registry.category("services").add("myService", myService);

export class NotificationSystray extends Component {
    static components = {
        Dropdown, NotificationItem
    }

    setup() {
        this.orm = useService("orm");
        this.user = useService("user");
        this.dropdownRef  = useRef(null)
        this.busService = this.env.services.bus_service
        this.channel = "vitech_notification"
        this.busService.addChannel(this.channel)
        this.busService.addEventListener("notification", this.onMessage.bind(this))
        this.root = document.getElementById('o-vitech-NotificationSystray');
        this.notificationSystray = useNotificationsSystray();
        this.hasTouch = hasTouch;
        this.installPrompt = useState(useService("installPrompt"));
        this.action = useService("action");
        this.ui = useState(useService("ui"));
        // console.log(this.user)
        this.state = useState({
            activeTab: 'all',
            isOpen: false,
            loading: false,
            counter_loading: 10,
            counter_loading_today: 10,
            counter_loading_unread: 10,

            notificationData: [
                {
                    id: 1,
                    body: "Ví dụ thông báo về khách hàng",
                    date_time: DateTime.now(),
                    display_name: "Thông báo khách hàng",
                    icon_src: "/vitech_notification/static/img/contact.svg",
                    is_muted: 0,
                    is_read: 0,
                    is_hide: 0,
                    onClick: "(isMarkAsRead) => isMarkAsRead ? console.log('mark as read') : console.log('on click action')",
                    onSwipeRight: "hasTouch() ? { action: () => {console.log('mark as read')}, icon: 'fa-times-circle', bgColor: 'bg-warning' } : undefined",
                },
                {
                    id: 2,
                    body: "Ví dụ thông báo về dự án",
                    date_time: DateTime.utc(2024, 8, 12),
                    display_name: "Thông báo dự án",
                    is_muted: 0,
                    is_read: 0,
                    is_hide: 0,
                    icon_src: "/vitech_notification/static/img/project.svg",
                    onClick: "(isMarkAsRead) => isMarkAsRead ? console.log('mark as read') : console.log('on click action')",
                    onSwipeRight: "hasTouch() ? { action: () => {console.log('mark as read')}, icon: 'fa-times-circle', bgColor: 'bg-warning' } : undefined",
                },
                {
                    id: 3,
                    body: "Ví dụ thông báo về sản phẩm",
                    date_time: DateTime.utc(2024, 8, 1),
                    display_name: "Thông báo sản phẩm",
                    is_muted: 1,
                    is_read: 0,
                    is_hide: 0,
                    icon_src: "/vitech_notification/static/img/department.svg",
                    onClick: "(isMarkAsRead) => isMarkAsRead ? console.log('mark as read') : console.log('on click action')",
                    onSwipeRight: "hasTouch() ? { action: () => {console.log('mark as read')}, icon: 'fa-times-circle', bgColor: 'bg-warning' } : undefined",
                },
                {
                    id: 4,
                    body: "Ví dụ thông báo về nhân viên",
                    date_time: DateTime.utc(2024, 7, 22),
                    display_name: "Thông báo nhân viên",
                    is_muted: 1,
                    is_read: 0,
                    is_hide: 0,
                    icon_src: "/vitech_notification/static/img/employee.svg",
                    onClick: "(isMarkAsRead) => isMarkAsRead ? console.log('mark as read') : console.log('on click action')",
                    onSwipeRight: "hasTouch() ? { action: () => {console.log('mark as read')}, icon: 'fa-times-circle', bgColor: 'bg-warning' } : undefined",
                }
            ]
        })
        this._initIdForData();

        // useEffect(() => {
        //     const dropdownMenu = this.dropdownRef.current;
        //     dropdownMenu?.addEventListener("scroll", onScroll);
        //     dropdownMenu?.addEventListener("touchmove", onScroll);
        //
        //     return () => {
        //         dropdownMenu?.removeEventListener("scroll", onScroll);
        //         dropdownMenu?.removeEventListener("touchmove", onScroll);
        //     };
        // }, []);
        document.addEventListener("scroll", (event) => {
            console.log('asdasdasd')
        });
    }



    onMessage({detail: notifications}) {
        this._initIdForData()
        // notifications = notifications.filter(item => item.payload.channel === this.channel)
        //   notifications.forEach(item => {
        //       console.log(item)
        //       // this.state.data.push(item.payload.data)
        //   })
    }

    async _initIdForData() {
        const data = await this.orm.searchRead(
            'vitech.real.estate.notification', [["user_id", "=", this.user.userId], ['is_hide', '=', false]], ['id', 'name', 'body', 'model_id', 'view_type', 'view_ref', 'date_time', 'display_name', 'icon_src', 'is_muted', 'is_read', 'is_hide', 'user_id', 'type_display', 'record_id']);
        const dataConvert = data.map(item => {
            return {
                ...item,
                'date_time': DateTime.fromFormat(item.date_time, "yyyy-MM-dd HH:mm:ss", {zone: 'utc'}),
            }
        })
        this.state.notificationData = dataConvert.sort((a, b) => b.date_time - a.date_time)
    }

    onScroll() {
        const scrollPosition = window.innerHeight + window.scrollY;
        const pageHeight = document.documentElement.scrollHeight;
        console.log('check')
        if (scrollPosition >= pageHeight - 50 && !this.state.loading) {
            this.loadMoreData();
        }
    }

    async loadMoreData() {
        this.state.loading = true;

        await new Promise(resolve => setTimeout(resolve, 1000));
        if (this.state.activeTab == 'all') {
            this.state.counter_loading_today += 3
            this.state.counter_loading += 3;
            this.beforeTodayNotification;
        } else {
            if (this.state.activeTab == 'unread') {
                this.state.counter_loading_unread += 3
                this.unreadNotifications;
            }

        }
        this.state.loading = false;
    }

    beforeOpen() {
    }

    onClickNavTab(tabId) {
        if (this.state.activeTab === tabId) {
            return;
        }
        this.state.activeTab = tabId;
    }

    get tabs() {
        return [
            {
                icon: "fa fa-list",
                id: "all",
                label: "Tất cả"
            },
            {
                icon: "fa fa-envelope-o",
                id: "unread",
                label: "Chưa đọc",
            },
        ];
    }

    get counter() {
        return this.state.notificationData.filter(element => !element.is_read).length;
    }

    get allNotifications() {
        return this.state.notificationData.sort((a, b) => b.date_time - a.date_time);
    }

    get todayNotification() {
        const counter1 = this.state.notificationData.filter(element => element.date_time.toISODate() == DateTime.local().toISODate()).length;
        return this.state.notificationData.filter(element => element.date_time.toISODate() == DateTime.local().toISODate()).slice(0, this.state.counter_loading_today);
    }

    get beforeTodayNotification() {
        const counter1 = this.state.notificationData.filter(element => element.date_time.toISODate() < DateTime.local().toISODate()).length;
        return this.state.notificationData.filter(element => element.date_time.toISODate() < DateTime.local().toISODate()).slice(0, this.state.counter_loading);
    }

    get unreadNotifications() {
        const counter1 = this.state.notificationData.filter(notification => !notification.is_read).length;
        return this.state.notificationData.filter(notification => !notification.is_read).slice(0, this.state.counter_loading_unread);
    }

    get hasNotification() {
        return this.state.notificationData.length > 0;
    }

    set setHideNotification(notification) {
        notification.is_hide = 1;
    }

    async onClickThread(item) {
        if (!item.is_read) {
            item.is_muted = item.is_muted + 1
            item.is_read = 1
            await this.orm.write('vitech.real.estate.notification', [item.id], {
                is_muted: item.is_muted,
                is_read: item.is_read,
            });
        }
        const action = await this.orm.call('vitech.real.estate.notification', 'get_formview_action', [item.id, item.record_id, item.model_id, item.view_type, item.view_ref]);
        if (action) {
            this.action.doAction(action);
        }
        this._initIdForData()
        this.close()
    }

    async onClickMarkAsRead(item) {
        if (!item.is_muted) {
            item.is_muted = item.is_muted + 1
            item.is_read = 1
            await this.orm.write('vitech.real.estate.notification', [item.id], {
                is_muted: item.is_muted,
                is_read: item.is_read,
            });
            this._initIdForData()
        }
    }

    async onClickHide(item) {
        if (!item.is_hide) {
            item.is_hide = 1
            await this.orm.write('vitech.real.estate.notification', [item.id], {is_hide: item.is_hide,});
        }
        this._initIdForData()
    }

    close() {
        // hack: click on window to close dropdown, because we use a dropdown
        // without dropdownitem...
        document.body.click();
    }
}

NotificationSystray.template = "vitech.Notification";
export const systrayItem = {
    Component: NotificationSystray,
};
registry.category("systray").add("NotificationSystray", systrayItem, {sequence: 26});
