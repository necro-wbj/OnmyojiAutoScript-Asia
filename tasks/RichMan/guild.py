# This Python file uses the following encoding: utf-8
# @author runhey
# github https://github.com/runhey
import time
import re

from module.logger import logger
from module.atom.image import RuleImage

from tasks.GameUi.page import page_main, page_guild
from tasks.GameUi.game_ui import GameUi
from tasks.Component.Buy.buy import Buy
from tasks.RichMan.assets import RichManAssets
from tasks.RichMan.config import GuildStore

class Guild(Buy, GameUi, RichManAssets):

    def execute_guild(self, con: GuildStore=None):

        if not con.enable:
            return
        logger.hr('Start guild', 1)
        self.ui_get_current_page()
        self.ui_goto(page_guild)
        while 1:
            self.screenshot()
            if self.appear(self.I_GUILD_CLOSE_RED):
                break
            if self.appear_then_click(self.I_GUILD_SHRINE, interval=0.8):
                continue
            if self.appear_then_click(self.I_GUILD_STORE, interval=1.1):
                continue
        logger.info('Enter guild store success')
        time.sleep(0.5)

        # 向下滑找到購買的物品，買完一項就重新截圖，商品位置會隨捲動改變
        blue_bought, scrap_bought, skin_bought = False, False, False
        max_swipes = 8
        swipe_count = 0
        while 1:
            self.screenshot()
            if not blue_bought and con.mystery_amulet and self.appear(self.I_GUILD_BLUE):
                # 蓝票
                self._guild_mystery_amulet()
                blue_bought = True
                continue
            if not scrap_bought and con.black_daruma_scrap and self.appear(self.I_GUILD_SCRAP):
                # 黑碎
                self._guild_black_daruma_scrap()
                scrap_bought = True
                continue
            if not skin_bought and con.skin_ticket and self.appear(self.I_GUILD_SKIN):
                # 皮肤券
                self._guild_skin_ticket(con.skin_ticket)
                skin_bought = True
                continue

            # 需要購買的物品都處理完了
            if ((not con.mystery_amulet or blue_bought)
                    and (not con.black_daruma_scrap or scrap_bought)
                    and (not con.skin_ticket or skin_bought)):
                logger.info('All guild store items processed')
                break
            # 滑到最下方了
            if self.appear(self.I_GUILD_SWIPE_CHECK):
                logger.info('Guild store reached the bottom')
                break
            # 避免無限循環
            if swipe_count >= max_swipes:
                logger.warning('Guild store swipe too many times')
                break

            # 向下滑動尋找商品，swipe 沒有回傳值，所以不靠回傳值計數
            self.swipe(self.S_GUILD_STORE)
            swipe_count += 1
            time.sleep(1.5)

        # 回去
        while 1:
            self.screenshot()
            if self.appear(self.I_GUILD_SHRINE):
                break
            if self.appear_then_click(self.I_GUILD_CLOSE_RED, interval=1):
                continue
            if self.appear_then_click(self.I_UI_BACK_YELLOW, interval=1):
                continue

    def _guild_mystery_amulet(self):
        # 蓝票
        logger.hr('功勳商店購買藍票 Guild mystery amulet', 2)
        self.screenshot()
        if not self.buy_check_money(self.O_GUILD_TOTAL, 240):
            return False
        number = self.check_remain(self.I_GUILD_BLUE)
        if number == 0:
            logger.warning('No mystery amulet can buy')
            return False
        self.buy_more(self.I_GUILD_BLUE, number)
        time.sleep(0.5)
        return True

    def _guild_black_daruma_scrap(self):
        # 黑碎
        logger.hr('功勳商店購買黑蛋碎片 Guild black daruma scrap', 2)
        self.screenshot()
        if not self.buy_check_money(self.O_GUILD_TOTAL, 200):
            return False
        number = self.check_remain(self.I_GUILD_SCRAP)
        if number == 0:
            logger.warning('No black daruma can buy')
            return False
        self.buy_one(self.I_GUILD_SCRAP, self.I_GUILD_CHECK_SCRAP)
        time.sleep(0.5)
        return True

    def _guild_skin_ticket(self, num: int = 0):
        # 皮肤券
        logger.hr('功勳商店購買皮膚券 Guild skin ticket', 2)
        if num == 0:
            logger.warning('No buy skin ticket')
            return False
        self.screenshot()
        if not self.buy_check_money(self.O_GUILD_TOTAL, 50):
            return False
        # 检查功勋商店皮肤券 本周剩余数量
        number = self.check_remain(self.I_GUILD_SKIN)
        if number == 0:
            logger.warning('No skin ticket can buy')
            return False
        # 购买功勋商店皮肤券
        self.buy_more(self.I_GUILD_SKIN, number)
        time.sleep(0.5)
        return True

    def check_remain(self, image: RuleImage) -> int:
        self.screenshot()
        if not self.appear(image):
            logger.warning(f'check_remain: image not found, skip')
            logger.warning(f'沒找到图片 {image.file}, 可能是因为图片阈值过高或者roi不对，请检查后重试')
            return 0
        self.O_GUILD_REMAIN.roi[0] = image.roi_front[0] - 38
        self.O_GUILD_REMAIN.roi[1] = image.roi_front[1] + 83
        logger.info(f'Image roi {image.roi_front}')
        logger.info(f'Image roi {self.O_GUILD_REMAIN.roi}')
        self.screenshot()
        result = self.O_GUILD_REMAIN.ocr(self.device.image)
        logger.warning(result)
        if '級' in result or '级' in result or '解鎖' in result or '解锁' in result:
            logger.warning('商品尚未解鎖（寮等級不足），略過')
            return 0
        result = result.replace('？', '2').replace('?', '2').replace(':', '；')
        try:
            result = re.findall(r'\d+', result)[0]
            result = int(result)
        except:
            result = 0
        logger.info('Remain: %s' % result)
        return int(result)


if __name__ == '__main__':
    from module.config.config import Config
    from module.device.device import Device

    c = Config('oas1')
    d = Device(c)
    t = Guild(c, d)

    # t._guild_skin_ticket(5)
    t.execute_guild(con=c.rich_man.guild_store)


