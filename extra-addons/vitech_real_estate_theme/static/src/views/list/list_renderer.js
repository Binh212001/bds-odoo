/** @odoo-module **/

import {patch} from "@web/core/utils/patch";
import {ListRenderer} from "@web/views/list/list_renderer";
import {getActiveHotkey} from "@web/core/hotkeys/hotkey_service";
import {useBus, useService} from "@web/core/utils/hooks";
import {useSortable} from "@web/core/utils/sortable_owl";
import {useBounceButton} from "@web/views/view_hook";
import {onMounted, onWillUpdateProps, useEffect, useExternalListener, useRef, useState} from "@odoo/owl";
import {_t} from "@web/core/l10n/translation";
import {evaluateBooleanExpr} from "@web/core/py_js/py";

/**
 * @param {HTMLElement} parent
 */
function containsActiveElement(parent) {
    const {activeElement} = document;
    return parent !== activeElement && parent.contains(activeElement);
}

patch(ListRenderer.prototype, {

    setup() {
//        super.setup();
        this.orm = useService("orm");
        this.uiService = useService("ui");
        this.allColumns = this.processAllColumn(this.props.archInfo.columns, this.props.list);
        this.getOptionalActiveFields();
        this.cellClassByColumn = {};
        this.groupByButtons = this.props.archInfo.groupBy.buttons;
        this.state = useState({
//            list: this.props.list,
            columns: this.getActiveColumns(this.props.list),
        });
        this.tableRef = useRef("table");
//        console.log('column',this.state.columns)
//        console.log('records', this.props.list.records[0].data.name)
//        console.log('archInfo',this.__owl__.childEnv.config.breadcrumbs[0].name)
//        console.log('fieldNodes',this.props.archInfo.fieldNodes)
//        this._initIdForData();
        this.state = useState({
            ...this.state,
        });
        //todo
        this.firstCheckbox = true

        this.creates = this.props.archInfo.creates.length
            ? this.props.archInfo.creates
            : [{type: "create", string: _t("Add a line")}];

        onMounted(async () => {
            // Due to the way elements are mounted in the DOM by Owl (bottom-to-top),
            // we need to wait the next micro task tick to set the activeElement.
            await Promise.resolve();
            this.activeElement = this.uiService.activeElement;
        });
        this.resequencePromise = Promise.resolve();

        onWillUpdateProps((nextProps) => {
            this.allColumns = this.processAllColumn(nextProps.archInfo.columns, nextProps.list);
            this.state.columns = this.getActiveColumns(nextProps.list);
        });

        let dataRowId;
        this.rootRef = useRef("root");
//        this.model = useState(useModelWithSampleData(this.props.Model, this.modelParams));
        this.resequencePromise = Promise.resolve();
        useSortable({
            enable: () => this.canResequenceRows,
            // Params
            ref: this.rootRef,
            elements: ".o_row_draggable",
            handle: ".o_handle_cell",
            cursor: "grabbing",
            // Hooks
            onDragStart: (params) => {
                const {element} = params;
                dataRowId = element.dataset.id;
                return this.sortStart(params);
            },
            onDragEnd: (params) => this.sortStop(params),
            onDrop: (params) => this.sortDrop(dataRowId, params),
        });

        if (this.env.searchModel) {
//            console.log('check')
            useBus(this.env.searchModel, "focus-view", () => {
                if (this.props.list.model.useSampleModel) {
                    return;
                }
//                console.log('check')
//                const nextTh = this.tableRef.el.querySelector("thead th");
//                const toFocus = getElementToFocus(nextTh);
//                this.focus(toFocus);
//                this.tableRef.el.querySelector("tbody").classList.add("o_keyboard_navigation");
            });
        }

        useBus(this.props.list.model.bus, "FIELD_IS_DIRTY", (ev) => (this.lastIsDirty = ev.detail));

        useBounceButton(this.rootRef, () => {
            return this.showNoContentHelper;
        });
        useEffect(
            (editedRecord) => {
                if (editedRecord) {
                    this.keepColumnWidths = true;
                }
            },
            () => [this.props.list.editedRecord]
        );
//        useEffect(
//            () => [this.state.columns, this.isEmpty, this.props.list.offset, this.props.list.limit]
//        );

//        useEffect(
//            () => {
//                console.log(this.props.list)
//                console.log(this.props.list.groups?.length)
//                console.log(this.props.list.records?.length)
//            },
//        );

        //
        useExternalListener(window, "keydown", (ev) => {
            this.shiftKeyMode = ev.shiftKey;
        });
        useExternalListener(window, "keyup", (ev) => {
            this.shiftKeyMode = ev.shiftKey;
            const hotkey = getActiveHotkey(ev);
            if (hotkey === "shift") {
                this.shiftKeyedRecord = undefined;
            }
        });
        useExternalListener(window, "blur", (ev) => {
            this.shiftKeyMode = false;
        });

    },
    //todo
    isFirstCheckbox() {
        return this.firstCheckbox
    },
    //todo
    get getViewName() {
        return this.__owl__.childEnv.config.breadcrumbs[0].name;
    },
    //todo
    getTypeFieldNodes(column) {
        return this.props.archInfo.fieldNodes[column.name + "_0"]
    },
    //todo
    getStringLableField(column) {
        return this.props.archInfo.fieldNodes[column.name + "_0"].string
    },
    //todo
    hasIsFavorite(item) {
        return item.fieldNames.includes('is_favorite');
    },
    //todo
    async toggleIsFavorite(item) {
        event.stopPropagation();
        console.log(item.fieldNames.includes('is_favorite'));
        item.data.is_favorite = !item.data.is_favorite
        console.log(item.data.is_favorite)
        try {
            const record_id = item.resId;  // ID của record bạn muốn cập nhật
            const resmodel = item.config.resModel;
            const values = {
                is_favorite: item.data.is_favorite,
            };
            const result = await this.orm.write(resmodel, [record_id], values);
        } catch (error) {
            console.error("Có lỗi xảy ra:", error);
        }
    },
    async openRecord(record, ev) {
        if (ev.target.special_click) {
            return;
        }
        const recordAfterResequence = async () => {
            const recordIndex = this.props.list.records.indexOf(record);
            await this.resequencePromise;
            // row might have changed record after resequence
            record = this.props.list.records[recordIndex] || record;
        };
        if (!this.props.archInfo.noOpen) {
            this.props.openRecord(record);
        }
    },
    /**
     * @param {Object} record
     * @param {Object} column
     * @param {PointerEvent} ev
     */
    async onCellClicked(record, column, ev) {
        if (ev.target.special_click) {
            return;
        }
        const recordAfterResequence = async () => {
            const recordIndex = this.props.list.records.indexOf(record);
            await this.resequencePromise;
            // row might have changed record after resequence
            record = this.props.list.records[recordIndex] || record;
        };

        if ((this.props.list.model.multiEdit && record.selected) || this.isInlineEditable(record)) {
            if (record.isInEdition && this.props.list.editedRecord === record) {
                const cell = this.tableRef.el.querySelector(
                    `.o_selected_row div[name='${column.name}']`
                );
                if (cell && containsActiveElement(cell)) {
                    this.lastEditedCell = {column, record};
                    // Cell is already focused.
                    return;
                }
                this.focusCell(column);
                this.cellToFocus = null;
            } else {
                await recordAfterResequence();
                await this.props.list.enterEditMode(record);
                this.cellToFocus = {column, record};
                if (
                    column.type === "field" &&
                    record.fields[column.name].type === "boolean" &&
                    (!column.widget || column.widget === "boolean")
                ) {
                    if (
                        !this.isCellReadonly(column, record) &&
                        !this.evalInvisible(column.invisible, record)
                    ) {
                        await record.update({[column.name]: !record.data[column.name]});
                    }
                }
            }
        } else if (this.props.list.editedRecord && this.props.list.editedRecord !== record) {
            this.props.list.leaveEditMode();
        } else if (!this.props.archInfo.noOpen) {
            this.props.openRecord(record);
        }
    },
    /**
     * @param {KeyboardEvent} ev
     * @param { import('@web/model/relational_model/group').Group | null } group
     * @param { import('@web/model/relational_model/record').Record | null } record
     */
    onCellKeydown(ev, group = null, record = null) {
        if (this.props.list.model.useSampleModel) {
            return;
        }

        const hotkey = getActiveHotkey(ev);

        if (ev.target.tagName === "TEXTAREA" && hotkey === "enter") {
            return;
        }

        const closestCell = ev.target.closest("td, th, div");

        if (this.toggleFocusInsideCell(hotkey, closestCell)) {
            return;
        }

        const handled = this.props.list.editedRecord
            ? this.onCellKeydownEditMode(hotkey, closestCell, group, record)
            : this.onCellKeydownReadOnlyMode(hotkey, closestCell, group, record); // record is supposed to be not null here

        if (handled) {
            this.lastCreatingAction = false;
//            this.tableRef.el.querySelector("tbody").classList.add("o_keyboard_navigation");
            ev.preventDefault();
            ev.stopPropagation();
        }
    },
})
// ListRenderer.template = "vitech.theme.ListRenderer";
// console.log(ListRenderer.template);
ListRenderer.rowsTemplate = "vitech.theme.ListRenderer.Rows";
ListRenderer.recordRowTemplate = "vitech.theme.ListRenderer.RecordRow";
ListRenderer.groupRowTemplate = "vitech.theme.ListRenderer.GroupRow";