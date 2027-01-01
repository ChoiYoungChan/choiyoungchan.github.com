---
title:  "유니티에서 사용하는 합병 정렬(MergeSort) 핵심 정리"
excerpt: Unity에서 사용하는 합병 정렬(MergeSort)

categories:
  - Algorithm
tags:
  - [Algorithm, MergeSort, 합병 정렬, 정렬]

toc: true
toc_sticky: true
 
date: 2022-04-30
last_modified_at: 2027-01-02
---

## 개요
#### 합병 정렬(MergeSort)이란?
=> 분할 정복 알고리즘중 하나로 일반적으로 사용되는 정렬방식.<br> 
 구현했을때 안정 정렬에 속한다.<br> 
---

#### 분할 정복 방법 <br> 
* 문제를 작은 2개의 문제로 분리하고 각각을 해결한 다음, 결과를 모아서 원래의 문제를 해결하는 전략
* 대개 순환 호출을 이용하여 구현한다.
---

#### 정렬하는 과정
1. 분할(Devide) : 입력 배열을 같은 크기의 2개으 ㅣ부분 배열로 분할 한다.
2. 정복(Conquer) : 부분배열을 정렬한다. 부분 배열의 크기가 충분히 작지 않으면 순환 호출을 이용하여 다시 분할 정복 방법을 적용한다.
3. 결합(Combine) : 정렬된 부분 배열들을 하나의 배열에 합병한다.
<br>

![mergesort](https://user-images.githubusercontent.com/40765022/189512910-63127b9d-d415-4308-be86-5b0840ccb2c2.jpg)
> (이미지 출처 :https://medium.com/@paulsoham/merge-sort-63d75df76388)

<br>

* 장점
  * 최악 시간 복잡도 O(n log n)을 보장하지만 실제 시간은 데이터와 구현에 따라 달라진다.

*  단점
   * 정렬할 데이터의 양이 많은 경우에는 그만큼 이동횟수가 많아지므로 시간적 낭비도 많아지게 된다.
 <br>

## 유니티에서 예제
---

### 소스코드
아래 UI 예시는 쉼표로 구분된 유효한 정수 입력을 전제로 합니다. 실제 UI는 TryParse로 잘못된 입력을 처리하세요. 유니티를 기준으로 작성하였으나 기본적으로 C#이기때문에 숫자를 입력하고 출력하는 부분 외에는 바로 참고하셔도 무방합니다.<br><br>

[초기화 및 출력함수]<br>
``` C#
    #region private
    [SerializeField] InputField m_input_txt;
    [SerializeField] Text m_answer_txt;

    string[] m_split_text;
    string m_input_text, m_output_text;
    List<int> split_number_list;
    #endregion

    private void Awake()
    {
        m_input_text = null;
        m_output_text = null;

        split_number_list = new List<int>();
    }

    /// <summary>
    /// splite number and add in to list
    /// </summary>
    private void InitList()
    {
        split_number_list.Clear();
        m_output_text = string.Empty;
        m_input_text = m_input_txt.text;

        // split text of inputfield
        m_split_text = m_input_text.Split(',');

        // add splited text into int list(split_number_list) 
        for (int count = 0; count < m_split_text.Length; count++)
        {
            split_number_list.Add(int.Parse(m_split_text[count].Trim()));
        }
    }

    /// <summary>
    /// Show number list
    /// </summary>
    private void ShowText(List<int> _list_data)
    {
        for (int count = 0; count < _list_data.Count; count++)
        {
            m_output_text += _list_data[count].ToString() + " ";
        }

        // Display result of Sort
        m_answer_txt.text = m_output_text;
    }
```
<br>

[초기와 및 마지소트 실행]<br>

``` C#

    /// <summary>
    /// activate when press enter
    /// </summary>
    public void OnclickEnter()
    {
        InitList();
        ShowText(Devide(split_number_list));
    }
```
<br>

[정렬]<br>
``` C#
    private List<int> Merge(List<int> _left_list, List<int> _right_list)
    {
        //_left_list.Sort((a, b) => { return a > b ? 1 :-1; });
        List<int> mergedList = new List<int>();
        int leftIndex = 0;
        int rightIndex = 0;

        while((leftIndex < _left_list.Count) && (rightIndex < _right_list.Count))
        {
            if (_left_list[leftIndex] <= _right_list[rightIndex]) {
                mergedList.Add(_left_list[leftIndex]);
                leftIndex++;
            } else {
                mergedList.Add(_right_list[rightIndex]);
                rightIndex++;
            }
        }

        if(_left_list.Count > leftIndex) {
            for (int count = leftIndex; count < _left_list.Count; count++) {
                mergedList.Add(_left_list[count]);
            }
        } else if(_right_list.Count > rightIndex) {
            for (int count = rightIndex; count < _right_list.Count; count++) {
                mergedList.Add(_right_list[count]);
            }
        }

        return mergedList;
    }

    private List<int> Devide(List<int> _list)
    {
        if (_list.Count <= 1) return _list;
        int _middle_point = _list.Count / 2;

        List<int> _left_list = _list.ToList();
        List<int> _right_list = _list.ToList();

        _left_list.RemoveRange(_middle_point, (_list.Count - _middle_point));
        _left_list = Devide(_left_list);

        _right_list.RemoveRange(0, _middle_point);
        _right_list = Devide(_right_list);

        return Merge(_left_list, _right_list);
    }
```
<br>

[전체 코드]<br>
``` C#
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UI;
public class MergeSortManager : MonoBehaviour
{
    #region private
    [SerializeField] InputField m_input_txt;
    [SerializeField] Text m_answer_txt;

    string[] m_split_text;
    string m_input_text, m_output_text;
    List<int> split_number_list;
    #endregion

    private void Awake()
    {
        m_input_text = null;
        m_output_text = null;

        split_number_list = new List<int>();
    }

    /// <summary>
    /// splite number and add in to list
    /// </summary>
    private void InitList()
    {
        split_number_list.Clear();
        m_output_text = string.Empty;
        m_input_text = m_input_txt.text;

        // split text of inputfield
        m_split_text = m_input_text.Split(',');

        // add splited text into int list(split_number_list) 
        for (int count = 0; count < m_split_text.Length; count++)
        {
            split_number_list.Add(int.Parse(m_split_text[count].Trim()));
        }
    }

    /// <summary>
    /// Show number list
    /// </summary>
    private void ShowText(List<int> _list_data)
    {
        for (int count = 0; count < _list_data.Count; count++)
        {
            m_output_text += _list_data[count].ToString() + " ";
        }

        // Display result of Sort
        m_answer_txt.text = m_output_text;
    }

    private List<int> Merge(List<int> _left_list, List<int> _right_list)
    {
        //_left_list.Sort((a, b) => { return a > b ? 1 :-1; });
        List<int> mergedList = new List<int>();
        int leftIndex = 0;
        int rightIndex = 0;

        while((leftIndex < _left_list.Count) && (rightIndex < _right_list.Count))
        {
            if (_left_list[leftIndex] <= _right_list[rightIndex]) {
                mergedList.Add(_left_list[leftIndex]);
                leftIndex++;
            } else {
                mergedList.Add(_right_list[rightIndex]);
                rightIndex++;
            }
        }

        if(_left_list.Count > leftIndex) {
            for (int count = leftIndex; count < _left_list.Count; count++) {
                mergedList.Add(_left_list[count]);
            }
        } else if(_right_list.Count > rightIndex) {
            for (int count = rightIndex; count < _right_list.Count; count++) {
                mergedList.Add(_right_list[count]);
            }
        }

        return mergedList;
    }

    private List<int> Devide(List<int> _list)
    {
        if (_list.Count <= 1) return _list;
        int _middle_point = _list.Count / 2;

        List<int> _left_list = _list.ToList();
        List<int> _right_list = _list.ToList();

        _left_list.RemoveRange(_middle_point, (_list.Count - _middle_point));
        _left_list = Devide(_left_list);

        _right_list.RemoveRange(0, _middle_point);
        _right_list = Devide(_right_list);

        return Merge(_left_list, _right_list);
    }

    /// <summary>
    /// activate when press enter
    /// </summary>
    public void OnclickEnter()
    {
        InitList();
        ShowText(Devide(split_number_list));
    }
}
```
<br>

## 실무 예제: 한 개의 버퍼로 안정 정렬

원래 분할 과정에서 매번 목록을 복제하고 RemoveRange를 수행하면 할당과 복사량이 커진다. 아래는 구간 [lo,hi) 및 재사용 가능한 임시 배열 하나를 사용한다. key가 같은 경우 왼쪽 항목을 먼저 복사하는 것을 통해 안정성을 보장한다.

![병합 정렬에서 버퍼 재사용](/assets/images/editorial/algorithm-mergesort-deep-dive.svg)

*좌·우 구간 정렬 → 동점은 왼쪽 우선 → 임시 배열 1회 할당*

~~~csharp
using System;
public static class MergeSorter {
    public static void Sort<T>(T[] a,Comparison<T> cmp) {
        var tmp=new T[a.Length];
        Run(a,tmp,0,a.Length,cmp);
    }
    static void Run<T>(T[] a,T[] tmp,int lo,int hi,Comparison<T> cmp) {
        if(hi-lo<2)return;
        int mid=lo+(hi-lo)/2;
        Run(a,tmp,lo,mid,cmp);Run(a,tmp,mid,hi,cmp);
        int i=lo,j=mid,k=lo;
        while(i<mid && j<hi)
            tmp[k++]=cmp(a[i],a[j])<=0?a[i++]:a[j++];
        while(i<mid)tmp[k++]=a[i++];
        while(j<hi)tmp[k++]=a[j++];
        Array.Copy(tmp,lo,a,lo,hi-lo);
    }
}
~~~

예를 들어 (2,A),(1,B),(2,C) 순서인 레코드에서 2인 항목의 A,C 순서는 보존된다. T[]를 key 내림차순으로 정렬하려면 비교 함수를 바꾼다. 시간 최악 O(n log n), 추가 버퍼 O(n), 재귀 깊이 O(log n). 실제 실행 시간은 데이터 분포·할당·캐시 및 비교 비용에 따라 다르다. 안정성이 필요할 때 LINQ OrderBy 등 표준 기능도 비교한다. 기존 Unity UI는 반복 입력 때 리스트와 출력 문자열 초기화가 필요하다.


[Top](#){: .btn .btn--primary }{: .align-right}
