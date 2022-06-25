import anvil.secrets
import anvil.users
# Version Control
# v0.1: initial version with basic Trading functionalities
# v0.2: Webbot functionality, Spread Trade
# ---------------------------------------------------------
# Missing:
# Stop-Loss, Take Profit,  
##############################################################


import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import json
import numpy as np
import pandas as pd
import datetime
import time
import plotly.graph_objects as go
from . import _exchange_import
from . import _ftx


# Initial setup --> to be updated
#ftx_api_key = anvil.secrets.get_secret("ftx_api_key")
#ftx_api_secret = anvil.secrets.get_secret("ftx_api_secret")
'''url_API = 'https://ftx.com/api'
user1_ftx_api_key = "fvnZ3Rv-hzvTPSZzy1kF34GYuJfvubXHdcZc8whA"
user1_ftx_api_secret = "76llpF5rCdEaD2D3gJMcbM6R5qfyO8Ccc2XaPb8A"
user2_ftx_api_key = "nPW3cRUeIwTwS9WAQ5v1u30685FP7BNdqujVP2Hn"
user2_ftx_api_secret = "8zILq_8HxnCy3QX_OC41AH8AHtH0gKPfcRY3Zalg"
user3_ftx_api_key = "FAJVatYqv7rDjmHj7tg00NdWynhSmLPT7RhEkcmJ"
user3_ftx_api_secret = "3ECy6UzfcDW6FA8QRT3qJS6evx1w6GyXB-YDz88E"
user4_ftx_api_key = "_jht_n5iVhyEJOkVBE5ZvxGqQCV4QB0UXACUOci6"
user4_ftx_api_secret = "GJGVYj0R2GzYIb_w7RuSQzXS7O3phSuiniVomaJr"
user5_ftx_api_key = "1z8288WUvz5p5Lt1TjNy5hhmaULz4WOlcr10RJSN"
user5_ftx_api_secret = "tMIsVHEEvo_tQaTXS9uxvQPiq8qO0xEG-SsxSnLg"
user_list = ['user1_ms', 'user2_jf','user3_qq', 'user4_arf']'''

# -------------------- Own functions -----------------------------------


# -------------------- Overview Table -----------------------------------
@anvil.server.callable
def read_overview_table():
  return app_tables.overview_table.search()

@anvil.server.callable
def update_overview_table(coin1, coin2, coin3, subaccount, user):
  ftx_api_key = _exchange_import.select_user_key(user)
  ftx_api_secret = _exchange_import.select_user_secret(user) 

  if subaccount == 'Main_Account':
    subname = None
  else:
    subname = subaccount
  print('User, subaccount, key:')
  print(user, subaccount, ftx_api_key)
  client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)
  
  # delete all existing entries in table
  rows = app_tables.overview_table.search()
  for row in rows:
    row.delete()
    
  coin_list=[coin1,coin2,coin3]
  for coin in coin_list:
    # Add coin1 values
    price_coin = client.get_future(coin)['last']
    ask_coin = client.get_future(coin)['ask']
    bid_coin = client.get_future(coin)['bid']
    
    spread_coin = round((ask_coin - bid_coin),4)
    df_fund = pd.DataFrame(client.get_funding_rates())
    filt_fund = (df_fund['future'] == coin) # filter out current asset
    df_fund = df_fund.loc[filt_fund]
    # Set funding rate to 0.0 in case no PERP contract
    if 'PERP' in coin:
      funding_rate = round((df_fund['rate'].iloc[0] * 100),4) # extract funding rate and round
    else:
      funding_rate = 0.0
    df_pos_coin = client.get_position(coin)
    if df_pos_coin == None:
      no_coin = 0.0
    else:
      no_coin = df_pos_coin['netSize']
    total_coin = round((no_coin * price_coin),4)
    app_tables.overview_table.add_row(coin=coin, price_usd=price_coin,best_bid=bid_coin,best_ask=ask_coin,coin_spread=spread_coin,
                                      funding_rate=funding_rate,nb_coins=no_coin,total_value_usd=total_coin)
    #print(price_coin, ask_coin, bid_coin)
    #print(funding_rate, no_coin, total_coin) 
  return

# -------------------- Order Table -----------------------------------
@anvil.server.callable
def read_order_table():
  return app_tables.order_table.search()

@anvil.server.callable
def update_order_table(coin1, coin2, coin3, subaccount, user):
  ftx_api_key = _exchange_import.select_user_key(user)
  ftx_api_secret = _exchange_import.select_user_secret(user)    
  
  if subaccount == 'Main_Account':
    subname = None
  else:
    subname = subaccount
  client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)
  
  # delete all existing entries in table
  rows = app_tables.order_table.search()
  for row in rows:
    row.delete()
  
  # Check for redundancies in coin1, 2 and 3
  # Do not repeat open orders if redundant
  coin_list=[coin1,coin2,coin3]
  if coin3 == coin2:
    if coin2 == coin1:
      coin_list=[coin1]
    elif coin3 == coin1:
      coin_list=[coin1,coin2]
  elif coin3 == coin1:
    coin_list=[coin1,coin2]

  for coin in coin_list:
    # Read open orders
    open_orders = client.get_open_orders(coin)
    df_open_orders = pd.DataFrame(open_orders)
    for i in range(len(df_open_orders)): # Add each open order to data table
        app_tables.order_table.add_row(coin=coin, id=df_open_orders.iloc[i]['id'], limit_price_usd=df_open_orders.iloc[i]['price'],side=df_open_orders.iloc[i]['side'], 
                                       remaining_size=df_open_orders.iloc[i]['remainingSize'], type=df_open_orders.iloc[i]['type'])
  return


# -------------------- Execute Trade -----------------------------------

# delete all existing entries in table
@anvil.server.callable
def delete_tradeexecution_table():
  rows = app_tables.trade_execution.search()
  for row in rows:
    row.delete()

@anvil.server.callable
def read_tradeexecution_table():
  return app_tables.trade_execution.search()

@anvil.server.callable
def update_tradeexecution_table(coin1, coin2, coin3, targetposition_selected, batchsize_selected, limitprice_selected, subaccount_selected, tradedirection_selected,
                 best_limit_checked, market_order_checked, reduce_only_checked, take_profit_checked, stop_loss_checked, trailing_stop_checked, slprice_selected, tpprice_selected, tsprice_selected, user_selected):
  
  if 'Spread' in tradedirection_selected: # Spread split into 1 Long and 1 Short trade
    # Leg 1 - Coin 1
    current_pos1 = _exchange_import.get_current_pos(subaccount_selected, coin1, user)
    delta_pos = targetposition_selected - current_pos1
    # Check correct Target Size
    if (delta_pos <= 0 and 'Long' in tradedirection_selected) or (delta_pos >= 0 and 'Short' in tradedirection_selected):
      print('Wrong Target Position!')
      return
    tradedirection_leg1 = tradedirection_selected.replace('Spread', 'Asset1')
    print('Spread - Leg1: ',tradedirection_leg1)
    print('Delta: ', delta_pos)
    # Fill execution table with created Long/Short trade
    app_tables.trade_execution.add_row(target_position=targetposition_selected, batch_size=batchsize_selected,limit_price=0,
      coin1 = coin1,coin2 = coin2,coin3 = coin3, subaccount = subaccount_selected,trade_direction = tradedirection_leg1,
      best_limit = best_limit_checked, market_order = market_order_checked, reduce_only = False, take_profit = False, stop_loss = False, )
    # Leg 2 - Coin 2 = opposite to coin 1
    current_pos2 = _exchange_import.get_current_pos(subaccount_selected, coin2, user)
    targetposition_leg2 = current_pos2 - delta_pos # Trade same nb of coins in opposite direction than coin1
    if 'Long' in tradedirection_selected:
      tradedirection_leg2 = 'Short_Asset2'
    else:
      tradedirection_leg2 = 'Long_Asset2'
    print('Spread - Leg2: ',tradedirection_leg2)
    print('Target Position - Leg2: ',targetposition_leg2)
    # Fill execution table with created Short/Long trade; opposite to trade 1
    app_tables.trade_execution.add_row(target_position=targetposition_leg2, batch_size=batchsize_selected,limit_price=0,
      coin1 = coin1,coin2 = coin2,coin3 = coin3, subaccount = subaccount_selected,trade_direction = tradedirection_leg2,
      best_limit = best_limit_checked, market_order = market_order_checked, reduce_only = False, take_profit = False, stop_loss = False, )

  else:
    app_tables.trade_execution.add_row(target_position=targetposition_selected, batch_size=batchsize_selected,limit_price=limitprice_selected,
      coin1 = coin1,coin2 = coin2,coin3 = coin3, subaccount = subaccount_selected,trade_direction = tradedirection_selected,
      best_limit = best_limit_checked, market_order = market_order_checked, reduce_only = reduce_only_checked, take_profit = take_profit_checked, 
                  stop_loss = stop_loss_checked, trailing_stop = trailing_stop_checked, sl_price = slprice_selected, tp_price = tpprice_selected, ts_price = tsprice_selected)

''' 
@anvil.server.callable
def update_tradejournal(stoploss_price, takeprofit_price, user):
  global ftx_api_key
  global ftx_api_secret
    
  for row in app_tables.trade_execution.search(): # Repeat for every trade in trade execution table
    # Read values for current coin
    coin1 = row['coin1']
    coin2 = row['coin2']
    coin3 = row['coin3']
    trade_direction = row['trade_direction']
    target_pos_f = float(row['target_position'])
    market_order = row['market_order']
    reduce_only = row['reduce_only']
    best_limit = row['best_limit']
    stop_loss = row['stop_loss']
    take_profit = row['take_profit']
    subaccount = row['subaccount']
    if row['batch_size']:
      batch_size_f = float(row['batch_size'])
    else:
      batch_size_f = 0.0
    limit_price = row['limit_price']
    if limit_price:
      limit_price_f = float(limit_price)
    else:
      limit_price_f = 0.0
    if (stop_loss and stoploss_price):
      stoploss_price_f = float(stoploss_price)
    else:
      stoploss_price_f = 0.0
    if (take_profit and takeprofit_price):
      takeprofit_price_f = float(takeprofit_price)
    else:
      takeprofit_price_f = 0.0

    
    # Check which is relevant coin base on trade_direction selection
    if '3' in trade_direction:
      coin = coin3
    elif '2' in trade_direction:
      coin = coin2
    else:
      coin = coin1
    print('Current Coin: ', coin)
    
    # Check which is relevant coin base on trade_direction selection
    if 'Long' in trade_direction:
      trade_type = 'Long'
    elif 'Short' in trade_direction:
      trade_type = 'Short'
    else:
      trade_type = 'Spread'
    print('Current Trade Type: ', trade_type)
    
    if user == user_list[1]:
      ftx_api_key = user2_ftx_api_key
      ftx_api_secret = user2_ftx_api_secret
    else:
      ftx_api_key = user1_ftx_api_key
      ftx_api_secret = user1_ftx_api_secret
    
    if subaccount == 'Main_Account':
      subname = None
    else:
      subname = subaccount  
    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)
    
    # Check current price
    if (market_order or best_limit):
      price_coin = client.get_future(coin)['last'] 
    else:
      price_coin = limit_price_f
    
    # Check current position
    current_pos_f = _exchange_import.get_current_pos(subname, coin, user)
    print('Current Position: ', current_pos_f)
    print('Subaccount: ', subname)
    trade_size_f = abs(target_pos_f - current_pos_f)
    trade_time = datetime.datetime.now()
    
    app_tables.trade_journal.add_row(trade_time=trade_time, type=trade_type, symbol=coin, size=trade_size_f, price=price_coin,
      stop_loss=stoploss_price_f, take_profit=takeprofit_price_f, subaccount = subaccount)'''
    
    
@anvil.server.callable
def execute_trade(subaccount, user):
  ftx_api_key = _exchange_import.select_user_key(user)
  ftx_api_secret = _exchange_import.select_user_secret(user)    
  #subaccount = 'Trading'    
  if subaccount == 'Main_Account':
    subname = None
  else:
    subname = subaccount
  client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subname)
  
  for row in app_tables.trade_execution.search(): # Repeat for every trade in trade execution table

    # Read values for current coin
    coin1 = row['coin1']
    coin2 = row['coin2']
    coin3 = row['coin3']
    trade_direction = row['trade_direction']
    target_pos_f = float(row['target_position'])
    if row['batch_size']:
      batch_size_f = float(row['batch_size'])
    else:
      batch_size_f = 0.0
    limit_price = row['limit_price']
    if limit_price:
      limit_price_f = float(limit_price)
    else:
      limit_price_f = 0.0
    
    market_order = row['market_order']
    reduce_only = row['reduce_only']
    best_limit = row['best_limit']
    stop_loss = row['stop_loss']
    take_profit = row['take_profit']
    trailing_stop = row['trailing_stop']
    sl_price = row['sl_price']
    tp_price = row['tp_price']
    ts_price = row['ts_price']
    
    if sl_price:
      sl_price_f = float(sl_price)
    else:
      sl_price_f = 0.0
    if tp_price:
      tp_price_f = float(tp_price)
    else:
      tp_price_f = 0.0
    if ts_price:
      ts_price_f = float(ts_price)
    else:
      ts_price_f = 0.0
    
    # Check which is relevant coin base on trade_direction selection
    if '3' in trade_direction:
      coin = coin3
    elif '2' in trade_direction:
      coin = coin2
    else:
      coin = coin1
    print('Current Coin: ', coin)
    
    # Check current position
    try:
      current_pos_f = _exchange_import.get_current_pos(subname, coin, user)
    except:
      current_pos_f = 0.0
    print('Current Position: ', current_pos_f)
    print('Subaccount: ', subname)
    
    # Get open orders for coin
    open_orders = app_tables.order_table.search(coin=coin)
    # For each row, pull out only the data we want to put into pandas
    dict_open_orders = [{'coin': r['coin'], 'price': r['limit_price_usd'], 'size': r['remaining_size'], 'side': r['side']} for r in open_orders]
    df_open_orders = pd.DataFrame.from_dict(dict_open_orders)
    if open_orders:
      size_highest_bid = _exchange_import.highest_bid_order(df_open_orders)
      size_lowest_ask = _exchange_import.lowest_ask_order(df_open_orders)
    else:
      df_open_orders = []
      size_highest_bid = 0.0
      size_lowest_ask = 0.0
    
    print(df_open_orders)
    
    if ('Short' in trade_direction):
      cond_direction = 'short'
    else:
      cond_direction = 'long'
    
    #open_orders_buy = app_tables.order_table.search(coin=coin,side='buy') # Example of combined search query
    #max_value = app_tables.order_table.search(tables.order_by("limit_price_usd", ascending=False))[0]['limit_price_usd']
    #min_value = app_tables.order_table.search(tables.order_by("limit_price_usd", ascending=True))[0]['limit_price_usd']
   
    # -------- Long trade --------
    if ('Long' in trade_direction) and not (stop_loss or trailing_stop):
      print('Long direction selected...')
      print('Size highest bid:', size_highest_bid)
      print('Batch size:', batch_size_f)
      try: # Filter only, if there is an existing order
        df_open_orders_long = df_open_orders.loc[df_open_orders['side'] == 'buy']
      except:
        df_open_orders_long = []
      if (len(df_open_orders_long)>0) and (size_highest_bid <= batch_size_f): # Check, if there is an existing dns order, other orders excluded by size
        if best_limit: # adapt open order to best price if best limit checked
          _exchange_import.adjust_order_price('long',coin,subname, user)
          print('adjust order price: No Trade')
        else:
          print('No Action')
      else:
        limit_price_f = _exchange_import.order_price('long',coin,limit_price,best_limit,subname, user) # calc order price
        if (target_pos_f > current_pos_f) and (batch_size_f > 0.0): # check correct trading input
          if reduce_only: # only long if in short position (not checked = np.NaN --> float)
            if (target_pos_f <= 0) and (current_pos_f <= 0):
              print('execute long')
              order_response = _exchange_import.execute_order('long', coin, market_order, current_pos_f, target_pos_f, batch_size_f, limit_price_f,subname, user)
            else:
              print('reduce only: No new Trade')
          else:
            order_response = _exchange_import.execute_order('long', coin, market_order, current_pos_f, target_pos_f, batch_size_f, limit_price_f,subname, user)
            print('execute long')
        else:
          print('No action: Current Position >= Target Position')
          trade_coins = 0.0
    
    # -------- Stop Loss --------
    elif stop_loss: 
      order_response = _exchange_import.execute_conditional_order(cond_direction, coin, True, current_pos_f, target_pos_f, batch_size_f, limit_price_f, sl_price_f, tp_price_f, ts_price_f, subname,'stop', user) # Only sell as market order
      print('Execute Stop Loss')
    
    # -------- Trailing Stop --------
    elif trailing_stop: 
      # NEED TO ADD CHECK FOR EXISTING TRAILING STOP --> ACTION !!!!
      open_cond_orders = _exchange_import.check_open_conditional_orders(coin,subaccount, user)
      try:
        existing_trail_stop_order = open_cond_orders['type'].str.contains('trailing_stop').any() # check if any existing trailing_stop order
      except:
        existing_trail_stop_order = False
      #print('Server: Open conditional orders? ', existing_trail_stop_order)
      if not existing_trail_stop_order:
        print('Server: Trailing Stop direction & price: ', cond_direction, ts_price_f)
        order_response = _exchange_import.execute_trailing_stop_order(cond_direction, coin, batch_size_f, ts_price_f, subname, user) # specific traling stop order
        print('Execute Trailing Stop')
      else:
        print('Existing trailing stop order, no trade!')
    

    # -------- Short trade --------
    if ('Short' in trade_direction) and not (stop_loss or trailing_stop):
      print('Short direction selected...')
      print('Size lowest ask:', size_lowest_ask)
      print('Batch size:', batch_size_f)
      try: # Filter only, if there is an existing order
        df_open_orders_short = df_open_orders.loc[df_open_orders['side'] == 'sell']
      except:
        df_open_orders_short = []
      if (len(df_open_orders_short)>0) and (size_lowest_ask <= batch_size_f): # Check, if there is an existing dns order, other orders excluded by size
        if best_limit: # adapt open order to best price if best limit checked
          order_response = _exchange_import.adjust_order_price('short',coin,subname, user)
          print('adjust order price: No Trade')
        else:
          print('No Action')
      else:
        limit_price_f = _exchange_import.order_price('short',coin,limit_price,best_limit,subname, user) # calc order price
        if (target_pos_f < current_pos_f) and (batch_size_f > 0.0): # check correct trading input
          if reduce_only: # only long if in short position (not checked = np.NaN --> float)
            if (target_pos_f >= 0) and (current_pos_f >= 0):
              print('execute short')
              order_response = _exchange_import.execute_order('short', coin, market_order, current_pos_f, target_pos_f, batch_size_f, limit_price_f,subname, user)
            else:
              print('reduce only: No new Trade')
          else:
            order_response = _exchange_import.execute_order('short', coin, market_order, current_pos_f, target_pos_f, batch_size_f, limit_price_f,subname, user)
            print('execute short')
        else:
          print('No action: Current Position <= Target Position')
          trade_coins = 0.0
    
  return
 


  
# Update Price Chart
@anvil.server.callable
def update_price_chart(coin1, coin2, user):
    ftx_api_key = _exchange_import.select_user_key(user)
    ftx_api_secret = _exchange_import.select_user_secret(user)    

    client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret)
    interval = 3600 # '1h'
    limit = 1000 # max. 1000 values
    time_start = datetime.date(2021,9,1)
    unix_start = time.mktime(time_start.timetuple())
    time_end = datetime.datetime.now()
    unix_end = time.mktime(time_end.timetuple())

    try:
        hist_coin1 = client.get_historical_data(coin1,interval,limit,unix_start,unix_end)
    except:
        hist_coin1 = []
    df_hist_coin1 = pd.DataFrame(hist_coin1)

    try:
        hist_coin2 = client.get_historical_data(coin2,interval,limit,unix_start,unix_end)
    except:
        hist_coin2 = []
    df_hist_coin2 = pd.DataFrame(hist_coin2)

    # Only provide data in plotly format; layout handled on client-side
    data = []
    trace = go.Scatter(
            x = df_hist_coin1['startTime'],
            y = df_hist_coin1['close'],
            mode = 'lines',
            name = coin1)
    data.append(trace)
    '''trace = go.Scatter(
            x = df_hist_coin2['startTime'],
            y = df_hist_coin2['close'],
            mode = 'lines',
            line = dict(dash='dot'),
            name = coin2)
    data.append(trace) '''  
    return data
  

# -------------------- WebBot -----------------------------------  

@anvil.server.http_endpoint('/webhook',methods=['POST'])
def internet_stream(**response):
  bb = anvil.server.request.body.get_bytes()
  data = json.loads(bb)
  if data['passphrase'] != "q1w2e3r4":
        return {
            "code": "error",
            "message": "Nice try, invalid passphrase"
        }
  
  order_response = ''
  direction = data['direction'].lower()
  action = data['action'].lower()
  coin = data['ticker'].upper() # Get coin from TV ticker
  coin = coin.replace('USDT', '') # Remove USDT from TV ticker
  coin = coin.replace('USD', '') # Remove USD from TV ticker
  coin_perp = coin + '-PERP' # Select asset
  print('Asset: ',coin_perp)
  market_order = data['market_order'] # True or False 
  subaccount = data['subaccount']
  print('Subaccount: ', subaccount)
  try:
    risk_level = float(data['risk'])
  except:
    risk_level = 0.005
  print('Risk Level: ', subaccount)

  client = _ftx.FtxClient(api_key=ftx_api_key, api_secret=ftx_api_secret, subaccount_name=subaccount)
  
  # Execute Bot Long Order
  if action == 'start_deal':
    print('execute order')
    price_perp = client.get_future(coin_perp)['last']
    ask_perp = client.get_future(coin_perp)['ask']
    bid_perp = client.get_future(coin_perp)['bid']
    collateral = _exchange_import.get_collateral(subaccount)
    max_risk = 0.02 # Max. % of equity to as risk
    if risk_level > 0.0:
      invest_ratio = max_risk / risk_level
    else:
      invest_ratio = 0.1 # Invest 10% of free collateral per trade
    try:
      current_pos = _exchange_import.get_current_pos(subaccount, coin_perp, user) # Current no of coins
    except:
      current_pos = 0.0
    order_size = collateral * invest_ratio / price_perp # No of coins to be ordered
    print(f'Order Size: {order_size:.4f}')
    if direction == 'long':
      target_pos = current_pos + order_size # Target position
      delta_pos = target_pos - current_pos
    else:
      target_pos = current_pos - order_size # Target position
      delta_pos = current_pos - target_pos
    batch_ratio = 5 # No of batches the new order shall be split into
    size_increment = client.get_market(coin_perp)['sizeIncrement']
    batch_size = max((order_size / batch_ratio), size_increment)
    limit_price = 0.0

    if market_order: # Check, if market order
      batch_size = 1.0
      order_response = _exchange_import.execute_order(direction, coin_perp, market_order, current_pos, target_pos, batch_size, limit_price, subaccount, user) # Perform order
    else:
      while ((delta_pos > 0) and (batch_size > 0.0)):
        if direction == 'long':
          batch_size_exec = min((target_pos-current_pos),batch_size)
        else:
          batch_size_exec = min((current_pos-target_pos),batch_size)
        print(f'Current Position: {current_pos:.4f}')
        print(f'Target Position: {target_pos:.4f}')
        print(f'Batch Size: {batch_size_exec:.4f}')
        try: # Filter only, if there is an existing order
          print('Open orders: ')
          df_open_orders_all = _exchange_import.get_open_order(coin_perp, subaccount)
          if direction == 'long':
            df_open_orders = df_open_orders_all.loc[df_open_orders_all['side'] == 'buy']
          else:
            df_open_orders = df_open_orders_all.loc[df_open_orders_all['side'] == 'sell']
          print(df_open_orders['price'], df_open_orders['size'])
        except:
          df_open_orders = []
          print('No open orders')
        print('Nb of open orders: ',len(df_open_orders))
        if len(df_open_orders)>0: # Check, if there is an existing order
          order_response = _exchange_import.adjust_order_price(direction, coin_perp, subaccount, user) # Adjust order to best bid price (front running)
          print('adjust order price: No Trade')
          time.sleep(5) # Wait X seconds
        else:
          limit_price = _exchange_import.best_order_price(direction,coin_perp,subaccount, user) # calc order price
          order_response = _exchange_import.execute_order(direction, coin_perp, market_order, current_pos, target_pos, batch_size_exec, limit_price, subaccount, user) # Perform order
          print('execute order')
        current_pos = _exchange_import.get_current_pos(subaccount, coin_perp, user) # Current no of coins
        if direction == 'long':
          delta_pos = target_pos - current_pos
        else:
          delta_pos = current_pos - target_pos
    
  
  # Execute Bot Close Order
  if action == 'close_order':
    print('close order')
    price_perp = client.get_future(coin_perp)['last']
    ask_perp = client.get_future(coin_perp)['ask']
    bid_perp = client.get_future(coin_perp)['bid']
    target_pos = 0.0 # Target position
    try:
      current_pos = _exchange_import.get_current_pos(subaccount, coin_perp, user) # Current no of coins
    except:
      current_pos = 0.0
    if current_pos >=0: # long position
      delta_pos = current_pos - target_pos
      order_direction = 'short'
    else:
      delta_pos = target_pos - current_pos
      order_direction = 'long'
    order_size = abs(current_pos - target_pos) # No of coins to be sold
    batch_ratio = 5 # No of batches the new order shall be split into
    size_increment = client.get_market(coin_perp)['sizeIncrement']
    batch_size = max((order_size / batch_ratio), size_increment)
    limit_price = 0.0

    if market_order: # Check, if market order
      batch_size = 10.0
      order_response = _exchange_import.execute_order(order_direction, coin_perp, market_order, current_pos, target_pos, batch_size, limit_price, subaccount, user) # Perform order
    else:
      while ((delta_pos > 0) and (batch_size > 0.0)):
        batch_size_exec = min(delta_pos,batch_size)
        try: # Filter only, if there is an existing order
          print('Open orders: ')
          df_open_orders_all = _exchange_import.get_open_order(coin_perp, subaccount)
          if order_direction == 'long':
            df_open_orders = df_open_orders_all.loc[df_open_orders_all['side'] == 'buy']
          else:
            df_open_orders = df_open_orders_all.loc[df_open_orders_all['side'] == 'sell']
          print(df_open_orders['price'], df_open_orders['size'])
        except:
          df_open_orders = []
          print('No open orders')
        print('Nb of open orders: ',len(df_open_orders))
        if len(df_open_orders)>0: # Check, if there is an existing order
          order_response = _exchange_import.adjust_order_price(order_direction,coin_perp,subaccount, user) # Adjust order to best bid price (front running)
          print('adjust order price: No Trade')
          time.sleep(5) # Wait X seconds
        else:
          limit_price = _exchange_import.best_order_price(order_direction,coin_perp,subaccount, user) # calc order price
          order_response = _exchange_import.execute_order(order_direction, coin_perp, market_order, current_pos, target_pos, batch_size_exec, limit_price, subaccount, user) # Perform order
          print('execute short perp')
        current_pos = _exchange_import.get_current_pos(subaccount, coin_perp, user) # Current no of coins
        if order_direction == 'short':
          delta_pos = current_pos - target_pos
        else:
          delta_pos = target_pos - current_pos
  
  if order_response:
    return {
      "code": "success",
      "message": "order executed"}
  else:
    print("order failed")
    return {
      "code": "error",
      "message": "order failed"}
  
  #return(collateral)

    