# Package review corrections

The first [package review](PackageReview.csv) identified these three discrepancies.

## Final disposition

- FL1600 uses TDK ACT1210G-800-2P-TL10. The [TDK drawing](https://media.digikey.com/pdf/Data%20Sheets/TDK%20PDFs/ACT1210G_Type_DS.pdf#page=3) confirms a 4.1 by 1.6 mm pad envelope. The [current series sheet](https://product.tdk.com/system/files/dam/doc/product/emc/emc/cmf_cmc/catalog/cmf_automotive_signal_act1210g_en.pdf) describes compatibility with the previous 100BASE-T1 application. Test the assembled interface.
- U710–713 and U2201 now use Toshiba SOP18-P-375-1.27 lands, with the 7.0 by 12.5 mm body from the [package drawing](https://toshiba.semicon-storage.com/info/TBD62083AFG_datasheet_en_20220401.pdf?did=30523).
- D1601 now has pin 1 on ground and pin 2 on SW_LED1_A. This matches the footprint cathode indication. The connectivity script checks both pins.

The [current review](../PROCUREMENT.md) includes subsequent corrections for other components.
