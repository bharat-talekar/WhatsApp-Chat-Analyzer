import pandas as pd
import re


def preprocessor(data):
    """
    Preprocesses raw WhatsApp text data into a structured Pandas DataFrame.
    """
    # Pattern to extract date and time (adjust if your export format differs)
    pattern = r'\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}\s-\s'

    # Split data based on the pattern
    messages = re.split(pattern, data)[1:]
    dates = re.findall(pattern, data)

    # Create DataFrame
    df = pd.DataFrame({'user_message': messages, 'message_date': dates})

    # Convert message_date type to datetime
    df['message_date'] = pd.to_datetime(df['message_date'], format='%d/%m/%Y, %H:%M - ')
    df.rename(columns={'message_date': 'date'}, inplace=True)

    users = []
    clean_messages = []

    for message in df['user_message']:
        # Split by the first colon to separate user name and their message
        entry = re.split(r'([\w\W]+?):\s', message, maxsplit=1)

        if len(entry) > 1:  # Indicates it's a standard message from a user
            users.append(entry[1])
            clean_messages.append(entry[2])
        else:  # Indicates it's a group notification (e.g., "User added someone")
            users.append('group_notification')
            clean_messages.append(entry[0])

    df['user'] = users
    df['message'] = clean_messages

    # Drop the combined column as it's no longer needed
    df.drop(columns=['user_message'], inplace=True)

    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name']  = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    from numpy import e
    period = []
    for hour in df[['day_name', 'hour']]['hour']:
        if hour == 23:
            period.append(str(hour) + "-" + str('00'))
        elif hour == 0:
            period.append(str('00') + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))

    df['periob'] = period




    return df