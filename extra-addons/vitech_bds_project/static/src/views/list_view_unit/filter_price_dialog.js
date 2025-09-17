/** @odoo-module */

import {Dialog} from "@web/core/dialog/dialog";
import {Component, useEffect, useRef, useState} from "@odoo/owl";

/**
* creating a dialogue to show camera
*/


export class FilterPriceDialog extends Component {
   minPrice = 100000000
   maxPrice = 1000000000000;
   stepPrice = 100000000
   static searchId

   setup() {
       this.progressbar = useRef('progress')
       this.priceGap = 100000000
       this.price = useState({
           min: this.minPrice,
           max: this.maxPrice
       })

       useEffect(() => {
           this.updateProgressBar()

       }, () => [this.price.max, this.price.min]);


   }

   thousandSeparatorFormat(value) {
       return value.toLocaleString()
   }

   _getPriceNumberFromEvent(ev, defaultPrice) {
       const val = ev.target.value.replace(/\D/g, '') || defaultPrice
       return parseInt(val, 10)
   }

   onMinInput(ev) {
       const priceNumber = this._getPriceNumberFromEvent(ev, this.minPrice)
       if (this.price.max - this.price.min >= this.priceGap) {
           if (this.price.max - priceNumber >= this.priceGap) {
               this.price.min = priceNumber
               return
           }
       }
       this.price.min = this.price.max - this.priceGap
       this.render()

   }

   onMaxInput(ev) {
       const priceNumber = this._getPriceNumberFromEvent(ev, this.maxPrice)
       if (this.price.max - this.price.min >= this.priceGap) {
           if (priceNumber - this.price.min >= this.priceGap) {
               this.price.max = priceNumber
               return
           }
       }
       this.price.max = this.price.min + this.priceGap
       this.render()
   }

   updateProgressBar() {
       this.progressbar.el.style.left = ((this.price.min - this.minPrice) / (this.maxPrice - this.minPrice)) * 100 + '%';
       this.progressbar.el.style.right = (1 - ((this.price.max - this.minPrice) / (this.maxPrice - this.minPrice))) * 100 + '%';
   }

   get _searchModelFromParent() {
       return this.props.parent.env.searchModel
   }

   get _isPriceFilterCreated() {
       return FilterPriceDialog.searchId && this._searchModelFromParent.searchItems[FilterPriceDialog.searchId]
   }

   get _isPriceFilterEnable() {
       const index = this._searchModelFromParent.query.findIndex((queryElem) => queryElem.searchItemId === FilterPriceDialog.searchId);
       return index > -1
   }

   _confirm() {
       const searchModel = this._searchModelFromParent
       const description = `Giá khoảng từ ${this.thousandSeparatorFormat(this.price.min)} tới ${this.thousandSeparatorFormat(this.price.max)}`
       const domain = `[('price', ">=", ${this.price.min}),('price', "<=", ${this.price.max})]`
       if (!this._isPriceFilterCreated) {
           FilterPriceDialog.searchId = searchModel.nextId++
           //create filter price
           searchModel.searchItems[FilterPriceDialog.searchId] = {
               id: FilterPriceDialog.searchId,
               type: "filter",
               fieldName: 'price',
               domain,
               description,
               groupId: searchModel.nextGroupId++,
           };
           searchModel.toggleSearchItem(FilterPriceDialog.searchId);

       } else {

           if (this._isPriceFilterEnable) {
               searchModel.toggleSearchItem(FilterPriceDialog.searchId);
           }
           Object.assign(searchModel.searchItems[FilterPriceDialog.searchId], {
               domain,
               description,
           })
           searchModel.toggleSearchItem(FilterPriceDialog.searchId);
       }

       this.env.dialogData.close();
   }

   _cancel() {
       (this.env.dialogData).close()
   }
}

FilterPriceDialog.template = "vitech.FilterPriceDialog";
FilterPriceDialog.components = {Dialog};
FilterPriceDialog.defaultProps = {
   title: "Bộ lọc giá"
};