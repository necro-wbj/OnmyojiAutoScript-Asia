# This Python file uses the following encoding: utf-8
# @author runhey
# github https://github.com/runhey
import time

from module.logger import logger
from module.base.timer import Timer

from tasks.GameUi.page import page_main, page_guild
from tasks.GameUi.game_ui import GameUi
from tasks.Component.Buy.buy import Buy
from tasks.RichMan.mall.navbar import MallNavbar
from tasks.RichMan.config import Scales as ScalesConfig
from tasks.Utils.config_enum import DemonClass


class Scales(Buy, MallNavbar):

    def execute_scales(self, con: ScalesConfig=None):
        if not con:
            con = self.config.rich_man.scales
        if not con.enable:
            logger.info('Scales is not enable')
            return
        self._enter_scales()

        # 朴素的御魂
        self._scales_orochi_new(con.orochi_scales)
        # 首领御魂
        self._scales_demon(con.demon_souls, con.demon_class, con.demon_position)
        # 海国御魂
        self._scales_sea(con.picture_book_scrap, con.picture_book_rule)

    def _scales_buy_confirm(self, start_click, number: int = None) -> bool:
        start_click_count = 0
        while 1:
            self.screenshot()
            if self.appear(self.I_BUY_PLUS):
                break
            if self.appear(self.I_SCA_SELECT_1) and self.appear(self.I_SCA_SELECT_2):
                return True
            if self.appear_then_click(start_click, interval=1):
                start_click_count += 1
                if start_click_count >= 8:
                    logger.warning(f'Scales buy confirm failed, click {start_click.name} too many times')
                    return False
                continue
        # 设置购买的数量
        if number is None:
            self.appear_then_click(self.I_BUY_PLUS, interval=0.4)
            time.sleep(0.5)
            self.appear_then_click(self.I_BUY_PLUS, interval=0.4)
            return True
        else:
            # 四次截图数字都一样，就可以退出了
            number_record = []
            while 1:
                self.screenshot()
                current = self.O_BUY_NUMBER.ocr(self.device.image)
                if current >= number:
                    break
                number_record.append(current)
                if len(number_record) >= 4:
                    if number_record[0] == number_record[1] == number_record[2] == number_record[3]:
                        break
                    number_record.pop(0)

                if self.appear_then_click(self.I_BUY_ADD, interval=0.6):
                    continue
            return True

    def _scales_buy_more(self, start_click, number: int = None):
        # 重写
        if not self._scales_buy_confirm(start_click, number):
            logger.warning('Scales buy aborted before confirm')
            return

        # 购买确认
        missing = Timer(6, count=6)
        click_count = 0
        while 1:
            self.screenshot()
            if self.appear(self.I_SCA_SIX_STAR) or self.appear(self.I_SCA_REWARD):
                logger.info('Scales buy success')
                time.sleep(1)
                while 1:
                    self.screenshot()
                    if not self.appear(self.I_SCA_SIX_STAR):
                        break
                    if self.click(self.C_SCA_SOULS_GET, interval=1):
                        continue
                # 收获购买的东西
                logger.info('Scales get success')
                break

            button = self.buy_confirm_click()
            if self.buy_confirm_closed(button, missing):
                logger.warning('Scales buy confirm button is gone, the purchase window is closed')
                break
            if self.click(button, interval=5):
                click_count += 1
                if click_count >= 5:
                    logger.warning(f'Scales buy confirm clicked {click_count} times without reward, stop retry')
                    break
                continue

    def _scales_buy_sea_more(self, start_click, number: int = None):
        if not self._scales_buy_confirm(start_click, number):
            logger.warning('Scales sea buy aborted before confirm')
            return
        missing = Timer(6, count=6)
        click_count = 0
        while 1:
            self.screenshot()
            if self.appear(self.I_SCA_SELECT_1):
                break
            # 勾選「自動選擇」時不會出現選魂畫面，會直接出現獲得御魂
            if self.appear(self.I_SCA_SIX_STAR) or self.appear(self.I_SCA_REWARD):
                break
            button = self.buy_confirm_click()
            if self.buy_confirm_closed(button, missing):
                # 購買鈕消失又沒有選魂或獲得畫面，後面的迴圈會一直等，直接結束
                logger.warning('Scales sea buy confirm button is gone, the purchase window is closed')
                return
            if self.click(button, interval=3):
                click_count += 1
                if click_count >= 5:
                    # 後面的選魂迴圈沒有點擊，會一直等，直接結束
                    logger.warning(f'Scales sea buy confirm clicked {click_count} times without reward, stop retry')
                    return
                continue
        logger.info('Scales start select souls')
        # 选择魂
        while 1:
            self.screenshot()
            if self.appear(self.I_SCA_SIX_STAR) or self.appear(self.I_SCA_REWARD):
                logger.info('Scales buy success')
                time.sleep(1.8)
                while 1:
                    self.screenshot()
                    if not self.appear(self.I_SCA_SIX_STAR) and not self.appear(self.I_SCA_REWARD):
                        break
                    if self.click(self.C_SCA_SOULS_GET, interval=1.6):
                        continue
                # 收获购买的东西
                logger.info('Scales get success')
                break

            if self.appear_then_click(self.I_SCA_SELECT_1, interval=1.6):
                continue

    def _scales_orochi_new(self, buy_number: int):
        """
        要求必须是在御魂礼盒界面
        :param buy_number:
        :return:
        """
        logger.hr('密卷屋購買樸素御魂 Scales orochi', 3)
        if buy_number == 0:
            logger.info('The purchase quantity of Scales orochi is 0')
            return
        self.screenshot()
        # 检查是否出现了购买按钮
        if not self.appear(self.I_SCA_OROCHI_SCALES):
            logger.warning('Scales orochi is not appear')
            return
        while True:
            self.screenshot()
            # 检查剩余数量
            remain_number = self.O_SCA_NUMBER_OROCHI.ocr(self.device.image)
            if remain_number == 0:
                logger.warning(f'朴素御魂可购买数量: {remain_number}')
                return
            # 检查钱是否够
            cu, res, total = self.O_SCA_RES_OROCHI.ocr(self.device.image)
            if cu + res != total:
                logger.warning('OCR error')
                continue
            if cu < 50:
                logger.warning(f'紫色蛇皮不足,数量:{cu}')
                return
            # 购买
            self._scales_buy_more(self.I_SCA_OROCHI_SCALES)
            time.sleep(0.5)
    def _scales_orochi(self, buy_number: int):
        """
        要求必须是在御魂礼盒界面
        :param buy_number:
        :return:
        """
        scales_orochi_max = 40
        buy_number_backup = buy_number
        logger.hr('Scales orochi', 3)
        if buy_number == 0:
            logger.info('The purchase quantity of Scales orochi is 0')
            return
        self.screenshot()
        # 检查是否出现了购买按钮
        if not self.appear(self.I_SCA_OROCHI_SCALES):
            logger.warning('Scales orochi is not appear')
            return
        # 检查剩余数量
        remain_number = self.O_SCA_NUMBER_OROCHI.ocr(self.device.image)
        if remain_number == 0:
            logger.warning(f'The remaining purchase quantity of xx is {remain_number}')
            return
        if remain_number < buy_number:
            buy_number = remain_number
            logger.warning(f'Remaining purchase quantity is {remain_number}, buy_number is {buy_number}')
        # 检查钱是否够
        cu, res, total = self.O_SCA_RES_OROCHI.ocr(self.device.image)
        if cu + res != total:
            logger.warning('OCR error')
            return
        money_enough = cu >= 50*buy_number
        if not money_enough:
            logger.warning('Scales orochi money is not enough')
            # 判断够不够买2个
            if cu < 100:
                logger.warning('Scales orochi money can not buy two')
                return
        # 购买
        logger.info(f'Scales orochi buy money_enough {money_enough}')
        if (not money_enough) or (buy_number_backup==scales_orochi_max):
            logger.info('Scales orochi money is not enough, buy all')
            self._scales_buy_more(self.I_SCA_OROCHI_SCALES)
            self._scales_buy_more(self.I_SCA_OROCHI_SCALES)
        else:
            logger.info(f'Scales orochi buy {buy_number}')
            self._scales_buy_more(self.I_SCA_OROCHI_SCALES, buy_number)
        time.sleep(0.5)


    def _scales_demon(self, buy_number: int, buy_class: DemonClass=DemonClass.ODOKURO, buy_position: int=1):
        """
        要求必须是在御魂礼盒界面
        :param buy_number:
        :param buy_class:
        :param buy_position:
        :return:
        """
        logger.hr('密卷屋購買首領御魂 Scales demon', 3)
        if buy_number == 0:
            logger.info('The purchase quantity of Scales demon is 0')
            return
        self.screenshot()
        # 检查是否出现了购买按钮
        if not self.appear(self.I_SCA_DEMON_SOULS):
            logger.warning('Scales demon is not appear')
            return
        # 检查剩余数量
        remain_number = self.O_SCA_NUMBER_DEMON.ocr(self.device.image)
        if remain_number == 0:
            logger.warning(f'The remaining purchase quantity of xx is {remain_number}')
            return
        if remain_number < buy_number:
            buy_number = remain_number
            logger.warning(f'Remaining purchase quantity is {remain_number}, buy_number is {buy_number}')
        # 检查钱是否够
        current_money = self.O_SCA_RES_DEMON.ocr(self.device.image)
        if not isinstance(current_money, int):
            logger.warning('OCR error')
            return
        money_enough = current_money >= 50*buy_number
        if not money_enough:
            logger.warning('Scales demon money is not enough')
            # 判断够不够买2个
            if current_money < 100:
                logger.warning('Scales demon money can not buy two')
                return
            buy_number = current_money // 50
        # 选择购买的御魂和位置
        logger.info(f'Scales demon buy {buy_number} {buy_class} in {buy_position} position')
        match_class = {
            DemonClass.TSUCHIGUMO: self.I_SCA_DEMON_BOSS_TZZ,  # 土蜘蛛
            DemonClass.OBOROGURUMA: self.I_SCA_DEMON_BOSS_LC,  # 胧车
            DemonClass.ODOKURO: self.I_SCA_DEMON_BOSS_HKL,  # 荒骷髅
            DemonClass.NAMAZU: self.I_SCA_DEMON_BOSS_DZN,  # 地震鲶
            DemonClass.SHINKIRO: self.I_SCA_DEMON_BOSS_SQL,  # 蜃气楼
            DemonClass.GHOSTLY_SONGSTRESS: self.I_SCA_DEMON_BOSS_GLGJ,  # 鬼灵歌姬
            DemonClass.BOSS_7: self.I_SCA_DEMON_BOSS_YHH,  # 夜荒魂
            DemonClass.DAOHE_SUIJIAN: self.I_SCA_DEMON_BOSS_DHSJ,  # 稻荷穗箭
            DemonClass.FANGYUAN_CHUI: self.I_SCA_DEMON_BOSS_FYC,  # 纺缘锤
            DemonClass.YUEZHI_SHI: self.I_SCA_DEMON_BOSS_YZS,  # 月之石
            DemonClass.YUYAN_XINGPAN: self.I_SCA_DEMON_BOSS_YYXP,  # 预言星盘
            DemonClass.TIANYU_YUZHAN: self.I_SCA_DEMON_BOSS_TYYZ,  # 天羽羽斩
            DemonClass.BAZHI_JING: self.I_SCA_DEMON_BOSS_BZJ,  # 八咫镜
        }
        match_position = {
            1: self.C_SCA_DEMON_1,
            2: self.C_SCA_DEMON_2,
            3: self.C_SCA_DEMON_3,
            4: self.C_SCA_DEMON_4,
            5: self.C_SCA_DEMON_5,
            6: self.C_SCA_DEMON_6,
        }
        match_number = {
            1: '一',
            2: '二',
            3: '三',
            4: '四',
            5: '五',
            6: '六',
        }
        target_class = match_class[buy_class]
        target_position = match_position[buy_position]
        target_number = match_number[buy_position]
        # 1) 先点击首领御魂入口，直到入口按钮消失
        while 1:
            self.screenshot()
            if not self.appear(self.I_SCA_DEMON_SOULS):
                break
            if self.appear_then_click(self.I_SCA_DEMON_SOULS, interval=0.8):
                continue

        # 2) 搜索目标御魂，未找到则上滑继续找，找到后点击
        find_count = 0
        logger.info(f'Scales demon find target class: {target_class}')
        while 1:
            self.screenshot()
            if self.appear_then_click(target_class, interval=0.8):
                break
            self.swipe(self.S_SP_DOWN)
            time.sleep(3)
            find_count += 1
            if find_count >= 12:
                logger.warning(f'Can not find target demon class: {buy_class}')
                self._scales_demon_back()
                return

        # 选中目标后，点击兑换按钮
        self.ui_click(target_class, self.I_SCA_DEMON_BUY)
        # self.ui_click(target_position, self.I_SCA_DEMON_BUY)
        while 1:
            self.screenshot()
            result = self.O_SCA_DEMON_POSTION.ocr(self.device.image)
            if target_number in result:
                break
            if self.click(target_position, interval=0.7):
                continue
        # 购买
        # 一次最多可以买20个所以要分开来
        if buy_number >= 20:
            buy_cycles_number = buy_number // 20
            buy_res_number = buy_number % 20
        else:
            buy_cycles_number = None
            buy_res_number = buy_number
        if buy_cycles_number:
            for i in range(buy_cycles_number):
                self._scales_buy_more(self.I_SCA_DEMON_BUY)
                time.sleep(0.5)
        if buy_res_number:
            self._scales_buy_more(self.I_SCA_DEMON_BUY, buy_res_number)
            time.sleep(0.5)

        # 回到御魂礼盒界面
        self._scales_demon_back()

    def _scales_demon_back(self):
        """
        从首领御魂的选择界面回到御魂礼盒界面
        """
        while 1:
            self.screenshot()
            if self.appear(self.I_SCA_DEMON_SOULS):
                break
            if self.appear_then_click(self.I_UI_BACK_RED, interval=1):
                continue
            if self.click(self.C_SCA_SOULS_BACK, interval=1):
                continue

    def _scales_sea(self, buy_number: int, buy_rule: str='auto'):
        """

        :param buy_number:
        :param buy_rule:
        :return:
        """
        buy_number_backup = buy_number
        buy_number_max = 30
        logger.hr('密卷屋購買海國御魂 Scales sea', 3)
        if buy_number == 0:
            logger.info('The purchase quantity of Scales sea is 0')
            return
        self.screenshot()
        # 检查是否出现了购买按钮
        if not self.appear(self.I_SCA_PICTURE_BOOK):
            logger.warning('Scales sea is not appear')
            return
        # 检查剩余数量
        remain_number = self.O_SCA_NUMBER_SEA.ocr(self.device.image)
        if remain_number == 0:
            logger.warning(f'The remaining purchase quantity of xx is {remain_number}')
            return
        if remain_number < buy_number:
            buy_number = remain_number
            logger.warning(f'Remaining purchase quantity is {remain_number}, buy_number is {buy_number}')
        # 检查钱是否够
        current_money = self.O_SCA_RES_SEA.ocr(self.device.image)
        if not isinstance(current_money, int):
            logger.warning('OCR error')
            return
        money_enough = current_money >= 200*buy_number
        if not money_enough:
            logger.warning('Scales sea money is not enough')
            # 判断够不够买2个
            if current_money < 400:
                logger.warning('Scales sea money can not buy two')
                return
            buy_number = current_money // 200
        # 购买# 一次最多可以买10个所以要分开来
        logger.info(f'Scales sea buy {buy_number}')
        if buy_number >= 10:
            buy_cycles_number = buy_number // 10
            buy_res_number = buy_number % 10
        else:
            buy_cycles_number = None
            buy_res_number = buy_number
        if buy_cycles_number:
            for i in range(buy_cycles_number):
                self._scales_buy_sea_more(self.I_SCA_PICTURE_BOOK)
                time.sleep(0.5)
        if buy_res_number and buy_res_number >= 2:
            self._scales_buy_sea_more(self.I_SCA_PICTURE_BOOK)
            time.sleep(0.5)








if __name__ == '__main__':
    from module.config.config import Config
    from module.device.device import Device

    c = Config('oas1')
    d = Device(c)
    t = Scales(c, d)

    t.execute_scales()


