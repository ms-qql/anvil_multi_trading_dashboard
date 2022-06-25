import anvil.secrets
import anvil.users
import json
import pandas as pd
import time
#from binance.client import Client
#from pycoingecko import CoinGeckoAPI
from datetime import date
from datetime import timedelta
import hmac
import requests
from requests import Request
from . import _ftx

# Key functions for trading on FTX exchange

# ---------------------
# Add User:
# 1. Initial Setup
# 2. select_user_key
# 3. select_user_secret
# ---------------------

# Initial setup --> to be updated
user1_ftx_api_key = "fvnZ3Rv-hzvTPSZzy1kF34GYuJfvubXHdcZc8whA"
user1_ftx_api_secret = "76llpF5rCdEaD2D3gJMcbM6R5qfyO8Ccc2XaPb8A"
url_API = 'https://ftx.com/api'
user2_ftx_api_key = "nPW3cRUeIwTwS9WAQ5v1u30685FP7BNdqujVP2Hn"
user2_ftx_api_secret = "8zILq_8HxnCy3QX_OC41AH8AHtH0gKPfcRY3Zalg"
user3_ftx_api_key = "FAJVatYqv7rDjmHj7tg00NdWynhSmLPT7RhEkcmJ"
user3_ftx_api_secret = "3ECy6UzfcDW6FA8QRT3qJS6evx1w6GyXB-YDz88E"
user4_ftx_api_key = "_jht_n5iVhyEJOkVBE5ZvxGqQCV4QB0UXACUOci6"
user4_ftx_api_secret = "GJGVYj0R2GzYIb_w7RuSQzXS7O3phSuiniVomaJr"
user5_ftx_api_key = "1z8288WUvz5p5Lt1TjNy5hhmaULz4WOlcr10RJSN"
user5_ftx_api_secret = "tMIsVHEEvo_tQaTXS9uxvQPiq8qO0xEG-SsxSnLg"
user6_ftx_api_key = "w8E-TGGOP5kaeqQcPSpdaz1rTSqS8LrBSA1fQ83I"
user6_ftx_api_secret = "4FFj-7dUQZEzhTZhpTXHG2ENWevKZe7ap-VMraG6"
user7_ftx_api_key = "-sNV0g0-WSb9aLshaEevsUVZqutnJGpwTdMvQEWp"
user7_ftx_api_secret = "gq4a_d55-mh0HQ0vcViWWCQZYZi4HzBPUwX-BSF-"
user8_ftx_api_key = "xp5cB2cdSmFtXFQzrhsd5vPam7ejnoLbgomBu5X0"
user8_ftx_api_secret = "fpYXFUuXlX44DSF4IV5xZSVnVXQRjExa51dBWq9n"
#user_list = ['user1_ms', 'user2_jf','user3_qq', 'user4_arf', 'user5_anf']
user_list = ['user1_ms', 'user2_jf','user3_qq', 'user4_arf', 'user5_anf','user6_als','user7_ber','user8_mah']

def select_user_key(user):
  # ------------------ Add User ----------------------------
  if user == user_list[1]:
    ftx_api_key = user2_ftx_api_key
  elif user == user_list[2]:
    ftx_api_key = user3_ftx_api_key
  elif user == user_list[3]:
    ftx_api_key = user4_ftx_api_key
  elif user == user_list[4]:
    ftx_api_key = user5_ftx_api_key  
  elif user == user_list[5]:
    ftx_api_key = user6_ftx_api_key
  elif user == user_list[6]:
    ftx_api_key = user7_ftx_api_key
  elif user == user_list[7]:
    ftx_api_key = user8_ftx_api_key      
  else:
    ftx_api_key = user1_ftx_api_key
  return ftx_api_key

def select_user_secret(user):
  # ------------------ Add User ----------------------------
  if user == user_list[1]:
    ftx_api_secret = user2_ftx_api_secret
  elif user == user_list[2]: 
    ftx_api_secret = user3_ftx_api_secret 
  elif user == user_list[3]:
    ftx_api_secret = user4_ftx_api_secret   
  elif user == user_list[4]:
    ftx_api_secret = user5_ftx_api_secret     
  elif user == user_list[5]:
    ftx_api_secret = user6_ftx_api_secret 
  elif user == user_list[6]:
    ftx_api_secret = user7_ftx_api_secret   
  elif user == user_list[7]:
    ftx_api_secret = user8_ftx_api_secret       
  else:
    ftx_api_secret = user1_ftx_api_secret
  return ftx_api_secret

def best_order_price(direction,coin,subaccount, user):
# ------------------ Add User ----------------------------
    ftx_api_key = select_user_key(user)
    ftx_api_secret = select_user_secret(user)
    '''if user == user_list[1]:
      ftx_api_key = user2_ftx_api_key
      ftx_api_secret = user2_ftx_api_secret
    elif user == user_list[2]:
      ftx_api_key = user3_ftx_api_key
      ftx_api_secret = user3_ftx_api_secret 
    elif user == user_list[3]:
      ftx_api_key = user4_ftx_api_key
      ftx_api_secret = user4_ftx_api_secret      
    else:
      ftx_api_key = user1_ftx_api_key
      ftx_api_secret = user1_ftx_api_secret'''
    
    if subaccount == 'Main_Account':
        subname = None
    else:
        subname = subaccount
    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)

    price_increment = client.get_market(coin)['priceIncrement'] * 2 # Step for adjust order is 2-times the minimal step
    if direction == 'long':
        if 'USD' in coin: # In case of Spot
            bid = client.get_market(coin)['bid']
        else:
            bid = client.get_future(coin)['bid']
        limit_price_f = float(bid) + float(price_increment)
    elif direction == 'short':
        if 'USD' in coin: # In case of Spot
            ask = client.get_market(coin)['ask']
        else:
            ask = client.get_future(coin)['ask']
        limit_price_f = float(ask) - float(price_increment)
    else:
        limit_price_f = None
    return limit_price_f

def highest_bid_order(df_open_orders):
    # identify the highest bid and return the size of the order
    # df_open_orders = DataFram with all open orders
    try:
        df_open_bids = df_open_orders[df_open_orders['side'] == 'buy']
        highest_bid = df_open_bids.price.max()
        #print(highest_bid)
        filt = ((df_open_bids['price'] == highest_bid)) # Pick order with highest price
        size_highest_bid = float(df_open_bids.loc[filt]['size'])
    except:
        size_highest_bid = 0.0
    return size_highest_bid  


def lowest_ask_order(df_open_orders):
    # identify the lowest ask and return the size of the order
    # df_open_orders = DataFram with all open orders
    try:
        df_open_asks = df_open_orders[df_open_orders['side'] == 'sell']
        lowest_ask = df_open_asks.price.min()
        #print(lowest_ask)
        filt = ((df_open_asks['price'] == lowest_ask)) # Pick order with highest price
        size_lowest_ask = float(df_open_asks.loc[filt]['size'])
    except:
        size_lowest_ask = 0.0
    return size_lowest_ask

def order_price(direction,coin,limit_price,best_limit,subaccount, user):
    # identify the right order price dependant on selection of best limit order checkbox
    # direction = 'long' or 'short'
    # coin e.g. 'BTC-PERP'
    # limit_price: limit price input
    # best limit = use best limit: 'yes' or ''; otherwise usage of limit price input
    if best_limit:
      limit_price_f = best_order_price(direction,coin,subaccount, user)
    else:
      if limit_price:
        limit_price_f = float(limit_price)
      else:
        limit_price_f = 0.0
    return limit_price_f

def adjust_order_price(direction,coin,subaccount, user):
    # identify my best order and place it immediately after best bid or offer, if not the best one already
    # direction = 'long' or 'short'
    # coin e.g. 'BTC-PERP'
    # slightly different version compared to Webbot (try, except in Long direction; no. open_order condition)
    ftx_api_key = select_user_key(user)
    ftx_api_secret = select_user_secret(user)
    '''if user == user_list[1]:
      ftx_api_key = user2_ftx_api_key
      ftx_api_secret = user2_ftx_api_secret
    elif user == user_list[2]:
      ftx_api_key = user3_ftx_api_key
      ftx_api_secret = user3_ftx_api_secret 
    elif user == user_list[3]:
      ftx_api_key = user4_ftx_api_key
      ftx_api_secret = user4_ftx_api_secret      
    else:
      ftx_api_key = user1_ftx_api_key
      ftx_api_secret = user1_ftx_api_secret'''

    if subaccount == 'Main_Account':
        subname = None
    else:
        subname = subaccount
    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)
    open_orders = client.get_open_orders(coin)
    df_open_orders = pd.DataFrame(open_orders)
    #print(df_open_orders)

    if (direction == 'long') and open_orders:
        filt_side = (pd.DataFrame(open_orders)['side'] == 'buy')
        df_open_order = df_open_orders.loc[filt_side]
        filt = (df_open_order['price'] == df_open_order['price'].max())
        df_open_order = df_open_order.loc[filt]
        #print(df_open_order)
        highest_order_price = float(df_open_order['price'])
        highest_order_id = int(df_open_order['id'])
        if 'USD' in coin: # In case of Spot
            best_bid = client.get_market(coin)['bid']
        else:
            best_bid = client.get_future(coin)['bid']
        if highest_order_price <= best_bid:
            new_price = best_order_price(direction, coin, subaccount, user)
            modify = client.modify_order(highest_order_id,price=new_price)

    if (direction == 'short') and open_orders:
        filt_side = (pd.DataFrame(open_orders)['side'] == 'sell')
        df_open_order = df_open_orders.loc[filt_side]
        filt = (df_open_order['price'] == df_open_order['price'].min())
        df_open_order = df_open_order.loc[filt]
        print(df_open_order)
        lowest_order_price = float(df_open_order['price'])
        lowest_order_id = int(df_open_order['id'])
        if 'USD' in coin: # In case of Spot
            best_ask = client.get_market(coin)['ask']
        else:
            best_ask = client.get_future(coin)['ask']
        if lowest_order_price >= best_ask:
            print('adapt order')
            new_price = best_order_price(direction, coin, subaccount, user)
            modify = client.modify_order(lowest_order_id,price=new_price)
    return 'success'

def execute_order(direction, coin, market_order, no_coins, target_pos_f, batch_size_f, limit_price_f,subaccount, user):
    # execute market or limit order
    # direction = 'long' or 'short'
    # coin e.g. 'BTC-PERP'
    # market order = use market order: 'TRUE' or ''
    # no_coins: number of coins in position
    # target_pos_f: Target position (float)
    # batch_size_f: Batch size (float)
    # limit_price_f: Limit Price (float), also included when market order, but not used

    ftx_api_key = select_user_key(user)
    ftx_api_secret = select_user_secret(user)
    '''if user == user_list[1]:
      ftx_api_key = user2_ftx_api_key
      ftx_api_secret = user2_ftx_api_secret
    elif user == user_list[2]:
      ftx_api_key = user3_ftx_api_key
      ftx_api_secret = user3_ftx_api_secret 
    elif user == user_list[3]:
      ftx_api_key = user4_ftx_api_key
      ftx_api_secret = user4_ftx_api_secret      
    else:
      ftx_api_key = user1_ftx_api_key
      ftx_api_secret = user1_ftx_api_secret'''
      
    if subaccount == 'Main_Account':
        subname = None
    else:
        subname = subaccount
    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)
    size_increment = client.get_market(coin)['sizeIncrement']

    if direction == 'long':
        trade_coins = max(min((target_pos_f - no_coins), batch_size_f),size_increment) # Order size either batch size, or remaining to target size, or min size increment
        #trade_coins = min((target_pos_f - no_coins), batch_size_f) # Old version
        
        if market_order:
          try:
            result = client.place_order(coin, 'buy', None, trade_coins, type='market')
            print('Market Order')
          except:
            print('Market Order failed')
        else:
          try:
            result = client.place_order(coin, 'buy', limit_price_f, trade_coins, type='limit')
            print('Limit Order at {}'.format(limit_price_f))
          except:
            print('Limit Order failed')

    elif direction == 'short':
        trade_coins = max(min((no_coins - target_pos_f), batch_size_f),size_increment) # Order size either batch size, or remaining to target size, or min size increment
        #trade_coins = min((no_coins - target_pos_f), batch_size_f) # Old version
        if market_order:
          try:
            result = client.place_order(coin, 'sell', None, trade_coins, type='market')
            print('Market Order')
          except:
            print('Market Order failed')
        else:
          try:
            result = client.place_order(coin, 'sell', limit_price_f, trade_coins, type='limit')
            print('Limit Order at {}'.format(limit_price_f))
          except:
            print('Limit Order failed')

    return 'success'

def execute_conditional_order(direction, coin, market_order, no_coins, target_pos_f, batch_size_f, limit_price_f, sl_price_f, tp_price_f, ts_price_f, subaccount,cond_type, user):
    # execute market or limit order
    # direction = 'buy' or 'sell'
    # coin e.g. 'BTC-PERP'
    # market order = use market order: 'TRUE' or ''
    # no_coins: number of coins in position
    # target_pos_f: Target position (float)
    # batch_size_f: Batch size (float)
    # limit_price_f: Limit Price (float), also included when market order, but not used
    # subaccount = 'main_account' or any subaccount
    # cond_type: 'stop' or 'take_profit'

    ftx_api_key = select_user_key(user)
    ftx_api_secret = select_user_secret(user)
    '''if user == user_list[1]:
      ftx_api_key = user2_ftx_api_key
      ftx_api_secret = user2_ftx_api_secret
    elif user == user_list[2]:
      ftx_api_key = user3_ftx_api_key
      ftx_api_secret = user3_ftx_api_secret 
    elif user == user_list[3]:
      ftx_api_key = user4_ftx_api_key
      ftx_api_secret = user4_ftx_api_secret      
    else:
      ftx_api_key = user1_ftx_api_key
      ftx_api_secret = user1_ftx_api_secret'''
      
    if subaccount == 'Main_Account':
        subname = None
    else:
        subname = subaccount
    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)

    # Replace potential long / short with buy/sell as requested in ftx documentation
    if direction == 'long':
      cond_direction = 'buy'
    elif direction == 'short':
      cond_direction = 'sell'
    else:
      cond_direction = direction
      
    trade_coins = min((no_coins - target_pos_f), batch_size_f)
    print('Conditional Order - Parameters: ')
    print(coin, cond_direction, trade_coins, cond_type, limit_price_f, ts_price_f)
    #if cond_type == 'trailing_stop':
    #  print('Trailing Stop with stop of {}'.format(ts_price_f))
    #  result = client.place_trailing_stop_order(market=coin, side=cond_direction, size=trade_coins, type='trailing_stop', trail_value=ts_price_f)
    #else:
    result = client.place_conditional_order(market=coin, side=cond_direction, size=trade_coins, type=cond_type, trigger_price=limit_price_f)
    print('Conditional Limit Order at {}'.format(limit_price_f))
    return 'success'
    #def place_conditional_order(self, market: str, side: str, size: float, type: str = 'stop',limit_price: float = None, 
                              #reduce_only: bool = False, cancel: bool = True, trigger_price: float = None, trail_value: float = None


def check_open_conditional_orders(coin,subaccount, user):
    #global ftx_api_key
    #global ftx_api_secret
    ftx_api_key = select_user_key(user)
    ftx_api_secret = select_user_secret(user)
    '''if user == user_list[1]:
      ftx_api_key = user2_ftx_api_key
      ftx_api_secret = user2_ftx_api_secret
    elif user == user_list[2]:
      ftx_api_key = user3_ftx_api_key
      ftx_api_secret = user3_ftx_api_secret 
    elif user == user_list[3]:
      ftx_api_key = user4_ftx_api_key
      ftx_api_secret = user4_ftx_api_secret      
    else:
      ftx_api_key = user1_ftx_api_key
      ftx_api_secret = user1_ftx_api_secret'''
      
    if subaccount == 'Main_Account':
        subname = None
    else:
        subname = subaccount
    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)
    open_conditional_orders = client.get_open_conditional_orders(coin)
    df_open_conditional_orders = pd.DataFrame(open_conditional_orders)
    #print(df_open_conditional_orders)
    return df_open_conditional_orders
      
      
def execute_trailing_stop_order(direction, coin, batch_size_f, ts_price_f, subaccount, user):
    # execute trailing stop order
    # direction = 'buy' or 'sell'; needs to be sell for standard stop-loss type
    # coin e.g. 'BTC-PERP'
    # market order = use market order: 'TRUE' or ''
    # batch_size_f: no of coins
    # ts_price_f: price delta from current price to trigger trailing stop; neg. values if trailing stop below current price
    # subaccount = 'main_account' or any subaccount
    #execute_trailing_stop_order(cond_direction, coin, batch_size_f, ts_price_f, subname)
    
    ftx_api_key = select_user_key(user)
    ftx_api_secret = select_user_secret(user)
    '''if user == user_list[1]:
      ftx_api_key = user2_ftx_api_key
      ftx_api_secret = user2_ftx_api_secret
    elif user == user_list[2]:
      ftx_api_key = user3_ftx_api_key
      ftx_api_secret = user3_ftx_api_secret 
    elif user == user_list[3]:
      ftx_api_key = user4_ftx_api_key
      ftx_api_secret = user4_ftx_api_secret      
    else:
      ftx_api_key = user1_ftx_api_key
      ftx_api_secret = user1_ftx_api_secret'''
    if subaccount == 'Main_Account':
        subname = None
    else:
        subname = subaccount
    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)

    # Replace potential long / short with buy/sell as requested in ftx documentation
    if direction == 'long':
      cond_direction = 'buy'
    elif direction == 'short':
      cond_direction = 'sell'
    else:
      cond_direction = direction
      
    trade_size = batch_size_f
    print('Trailing Stop Order - Parameters: ', coin, cond_direction, trade_size, ts_price_f)
    result = client.place_trailing_stop_order(market=coin, side=cond_direction, size=trade_size, type='trailing_stop', trail_value=ts_price_f)
    print('Trailing Stop with stop of {}'.format(ts_price_f))
    return 'success'
    
    
def get_pos(subaccount, user):
# Get positions 
    #global ftx_api_key
    #global ftx_api_secret
    ftx_api_key = select_user_key(user)
    ftx_api_secret = select_user_secret(user)
    '''if user == user_list[1]:
      ftx_api_key = user2_ftx_api_key
      ftx_api_secret = user2_ftx_api_secret
    elif user == user_list[2]:
      ftx_api_key = user3_ftx_api_key
      ftx_api_secret = user3_ftx_api_secret 
    elif user == user_list[3]:
      ftx_api_key = user4_ftx_api_key
      ftx_api_secret = user4_ftx_api_secret      
    else:
      ftx_api_key = user1_ftx_api_key
      ftx_api_secret = user1_ftx_api_secret'''
    if subaccount == 'Main_Account':
        subname = None
    else:
        subname = subaccount

    print("Subname: ", subname)
    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)
    df_positions = pd.DataFrame(client.get_positions()) # Get current positions
    df_positions = df_positions.loc[:,['future','netSize']] # Select columns future & netSize for all rows
    filt_positions = abs(df_positions['netSize']) > 0.0 # Exclude None, NaN, 0.0
    df_positions = df_positions.loc[filt_positions]
    return df_positions


def get_current_pos(subaccount, coin, user):
# Get current positions
    df_pos = get_pos(subaccount, user)
    filt = (df_pos['future'] == coin) # Pick right coin
    print('Position data:', df_pos.loc[filt])
    try:
        current_pos = float(df_pos.loc[filt]['netSize'])
    except:
        current_pos = 0.0
    return current_pos


def get_collateral(subaccount, user):
# Get free collateral
    ftx_api_key = select_user_key(user)
    ftx_api_secret = select_user_secret(user)
    '''if user == user_list[1]:
      ftx_api_key = user2_ftx_api_key
      ftx_api_secret = user2_ftx_api_secret
    elif user == user_list[2]:
      ftx_api_key = user3_ftx_api_key
      ftx_api_secret = user3_ftx_api_secret 
    elif user == user_list[3]:
      ftx_api_key = user4_ftx_api_key
      ftx_api_secret = user4_ftx_api_secret      
    else:
      ftx_api_key = user1_ftx_api_key
      ftx_api_secret = user1_ftx_api_secret'''
    if subaccount == 'Main_Account':
        subname = None
    else:
        subname = subaccount
    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)
    df_coll = client.get_account_info()
    collateral = round(df_coll['freeCollateral'],2)
    return collateral