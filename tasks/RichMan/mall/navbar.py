# This Python file uses the following encoding: utf-8
# @author runhey
# github https://github.com/runhey
import re
import time

from module.logger import logger
from module.base.timer import Timer
from module.atom.ocr import RuleOcr

from tasks.GameUi.page import page_main, page_guild
from tasks.GameUi.game_ui import GameUi
from tasks.Component.Buy.buy import Buy
from tasks.RichMan.assets import RichManAssets



class MallNavbar(GameUi, RichManAssets):

    def _enter_consignment(self):
        """
        进入寄售屋
        :return:
        """
        self.ui_click(self.I_MALL_CONSIGNMENT, self.I_MALL_CONSIGNMENT_CHECK)
        self.wait_until_stable(self.I_MALL_CONSIGNMENT_CHECK, timer=Timer(1, count=1))

    def _enter_scales(self):
        """
        进入密卷屋 蛇皮
        :return:
        """
        self.ui_click(self.I_MALL_SCCALES, self.I_MALL_SCCALES_CHECK)
        self.wait_until_stable(self.I_MALL_SCCALES_CHECK, timer=Timer(1, count=1))

    def _enter_bondlings(self):
        """
        进入契灵
        :return:
        """
        self._enter_scales()
        self.ui_click(self.I_MALL_BONDLINGS_SURE, self.I_MALL_BONDLINGS_CHECK)
        self.wait_until_stable(self.I_MALL_BONDLINGS_CHECK, timer=Timer(1, count=1))

    def _enter_sundry(self):
        """
        进入杂货铺
        :return:
        """
        self.ui_click(self.I_MALL_SUNDRY, self.I_MALL_SUNDRY_CHECK)
        self.wait_until_stable(self.I_MALL_SUNDRY_CHECK, timer=Timer(1, count=1))

    def _enter_special(self):
        """
        进入特殊
        :return:
        """
        self._enter_sundry()
        self.ui_click(self.I_SIDE_SURE_SPECIAL, self.I_SIDE_CHECK_SPECIAL)
        self.wait_until_stable(self.I_SIDE_CHECK_SPECIAL, timer=Timer(1, count=1))

    def _enter_honor(self):
        """
        进入荣誉 屋
        :return:
        """
        self._enter_sundry()
        self.ui_click(self.I_SIDE_SUER_HONOR, self.I_SIDE_CHECK_HONOR)
        self.wait_until_stable(self.I_SIDE_CHECK_HONOR, timer=Timer(1, count=1))

    def _leave_honor(self):
        """
        鬥技頁的側欄會展開子分頁，友情點、勳章的位置會下移，所以先回到特殊頁
        :return:
        """
        self.screenshot()
        if self.appear(self.I_SIDE_CHECK_HONOR):
            self.ui_click(self.I_SIDE_SURE_SPECIAL, self.I_SIDE_CHECK_SPECIAL)
            self.wait_until_stable(self.I_SIDE_CHECK_SPECIAL, timer=Timer(1, count=1))

    def _enter_friendship(self):
        """
        友情点
        :return:
        """
        self._enter_sundry()
        self._leave_honor()
        self.ui_click(self.I_SIDE_SURE_FRIENDS, self.I_SIDE_CHECK_FRIENDS)
        self.wait_until_stable(self.I_SIDE_CHECK_FRIENDS, timer=Timer(1, count=1))

    def _enter_medal(self):
        """
        勋章
        :return:
        """
        self._enter_sundry()
        self._leave_honor()
        self.ui_click(self.I_SIDE_SURE_MEDAL, self.I_SIDE_CHECK_MEDAL)
        self.wait_until_stable(self.I_SIDE_CHECK_MEDAL, timer=Timer(1, count=1))

    def _enter_charisma(self):
        """
        魅力
        :return:
        """
        self._enter_sundry()
        self.ui_click(self.I_SIDE_SURE_CHARISMA, self.I_SIDE_CHECK_CHARISMA)
        self.wait_until_stable(self.I_SIDE_CHECK_CHARISMA, timer=Timer(1, count=1))

    def back_mall(self):
        """
        返回商城
        :return:
        """
        self.ui_click(self.I_UI_BACK_YELLOW, self.I_CHECK_MALL)
        self.wait_until_stable(self.I_CHECK_MALL, timer=Timer(1, count=1))

    def mall_money(self, money_ocr: RuleOcr) -> int:
        """
        读取货币栏数量。亚服大额数字会以「萬」显示，Digit 模式会漏掉单位
        :param money_ocr: 货币栏的 ocr
        :return: 读不到时回退成 Digit 的结果
        """
        fallback = money_ocr.ocr(self.device.image)
        raw = RuleOcr(roi=money_ocr.roi, area=money_ocr.area, mode='Single', method='Default',
                      keyword='', name=money_ocr.name).ocr(self.device.image)
        if not isinstance(raw, str):
            return fallback
        text = raw.replace(':', '.').replace('：', '.').replace('。', '.').replace('億', '亿').replace('萬', '万')
        match = re.search(r'(\d+(?:\.\d+)?)\s*([万亿]?)', text)
        if not match:
            return fallback
        value = float(match.group(1)) * {'': 1, '万': 10000, '亿': 100000000}[match.group(2)]
        logger.info(f'Mall money raw [{raw}] -> {int(value)}')
        return int(value)

    def mall_resource(self, index: int) -> int:
        """
        获取商城资源，
        :param index: 从左开始数
        :return:
        """
        match = {
            1: self.O_MALL_RESOURCE_1,
            2: self.O_MALL_RESOURCE_2,
            3: self.O_MALL_RESOURCE_3,
            4: self.O_MALL_RESOURCE_4,
            5: self.O_MALL_RESOURCE_5,
            6: self.O_MALL_RESOURCE_6,
        }
        self.screenshot()
        result = self.mall_money(match[index])
        # match = re.search(r'\d+', result)
        # result = int(match.group())
        if not isinstance(result, int):
            logger.warning(f'Get mall resource {index} error, result: {result}')
        if result == 0:
            logger.warning(f'Get mall resource {index} error, result: {result}')
        return result

    def mall_check_money(self, index: int, least: int) -> bool:
        return self.mall_resource(index) >= least

if __name__ == '__main__':
    from module.config.config import Config
    from module.device.device import Device

    c = Config('oas1')
    d = Device(c)
    t = MallNavbar(c, d)

